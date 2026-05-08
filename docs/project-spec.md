# Food Safety Intel Platform

Date: 2026-05-08

## Project summary
Build a local-first data product on top of the City of Chicago Food Inspections dataset. The project should ingest inspection records, structure operational and geographic features, extract reusable signal from violation text, and produce analytics plus a risk-oriented dashboard for food establishment monitoring.

## Dataset
**Primary source:** City of Chicago open data — Food Inspections (`4ijn-s7e5`)

Dataset notes:
- Coverage: January 1, 2010 to present
- Source type: public API / open data portal
- Category: Health & Human Services
- Core fields observed in live sample:
  - `inspection_id`
  - `dba_name`
  - `facility_type`
  - `risk`
  - `address`, `city`, `state`, `zip`
  - `inspection_date`
  - `inspection_type`
  - `results`
  - `violations`

## Why this project
This project is intentionally different from the main public themes already present on your GitHub portfolio.

It avoids overlap with:
- health KPI platforming
- churn / credit / fraud prediction
- energy price forecasting
- taxi fare prediction
- retail demand forecasting
- Formula 1 analytics

It adds a more distinctive mix of:
- public-sector operational analytics
- geospatial pattern analysis
- text mining from inspection violations
- risk scoring and monitoring

## Business question
Which establishments, facility types, neighborhoods, and recurring violation patterns are associated with elevated food-safety risk, and how can we prioritize follow-up attention using historical inspection outcomes?

## Decisions to support
Primary decisions:
- Prioritize establishments or facility segments for closer operational monitoring.
- Identify violation patterns most associated with failed inspections.
- Surface geographic hotspots where failure rates are persistently elevated.

Secondary decisions:
- Compare risk by facility type and inspection type.
- Track whether repeat failures cluster around the same businesses or categories.
- Support a dashboard workflow for exploration, ranking, and monitoring.

## Recommended project scope
### In scope
- Raw ingestion from the Chicago Food Inspections API
- Bronze / silver / gold modeling of inspection data
- Cleaning and normalization of facility, result, risk, and location fields
- Parsing or categorizing violation text into reusable themes
- Exploratory analytics on failures, repeats, and temporal trends
- Risk scoring or baseline failure prediction
- Stakeholder-facing dashboard / report views

### Out of scope for v1
- Live alerting to external systems
- Deep causal analysis of inspection policy changes
- OCR/document extraction from inspection PDFs
- Multi-city harmonization
- Complex production serving infrastructure

## Canonical analytical outputs
### Core descriptive outputs
- Fail/pass counts and rates over time
- Failure rates by facility type
- Failure rates by ZIP code / neighborhood proxy
- Most frequent and most severe recurring violation patterns
- Repeat-failure establishment leaderboard

### Predictive / scoring outputs
- Probability of inspection failure or serious outcome
- Heuristic risk score by establishment
- Violation-pattern features from free-text comments
- Establishment risk segments / clusters

## KPI and metric definitions
### Inspection volume KPIs
- `inspections`: count of inspection events
- `unique_establishments`: count of distinct businesses or normalized locations
- `failed_inspections`: count of inspections with `results = Fail`
- `passed_inspections`: count of inspections with `results = Pass`
- `conditional_pass_inspections`: count of inspections with `results = Pass w/ Conditions`

### Risk KPIs
- `failure_rate`: failed_inspections / inspections
- `high_risk_share`: inspections with high-risk designation / inspections
- `repeat_failure_count`: number of establishments with more than one failed inspection in the lookback window
- `repeat_failure_rate`: establishments with repeated failures / establishments with at least one inspection

### Text / quality KPIs
- `violation_mentions`: number of parsed violation items
- `critical_violation_share`: share of inspections containing critical or priority-like violation patterns, where derivable
- `top_violation_theme_frequency`: count or share by extracted theme

## Recommended reporting grain
Primary gold output grain:
- One row per `inspection_id`

Supporting marts:
- `date x zip x facility_type`
- `date x facility_type`
- `establishment x inspection_date`
- `violation_theme x period`

## Canonical business rules
- Treat `inspection_id` as the primary event key where stable.
- Use the source `results` field as the canonical inspection outcome.
- Normalize `results` into a small controlled set such as `pass`, `fail`, `pass_with_conditions`, `other`.
- Normalize `risk` into a consistent ordered category set.
- Preserve raw `violations` text in silver, and derive parsed themes/features in downstream models.
- If establishment identity is messy, document the chosen surrogate approach clearly, for example normalized name + address.
- Keep geographic outputs at a privacy-safe aggregation level unless the product explicitly intends establishment-level display.

## Recommended datasets / model contracts
### Bronze
- `bronze_food_inspections_raw`
  - minimally cleaned API pulls
  - append-friendly
  - preserve source fields as close to raw as possible

### Silver
- `dim_establishment`
- `fct_inspection`
- `bridge_inspection_violation`

Suggested silver columns for `fct_inspection`:
- `inspection_id`
- `establishment_id`
- `dba_name_raw`
- `facility_type`
- `risk_level`
- `inspection_date`
- `inspection_type`
- `result_raw`
- `result_normalized`
- `zip`
- `address_normalized`
- `latitude` / `longitude` if available or derivable later
- `violations_raw`
- `record_loaded_at`

### Gold
- `fct_food_safety_monitoring`
- `agg_food_safety_geo_daily`
- `agg_food_safety_facility_type_daily`
- `agg_violation_themes`
- `establishment_risk_score`

## Suggested analyses
1. Outcome distribution by facility type and risk level
2. Time trend of failures and pass-with-conditions
3. Repeat-failure analysis by establishment
4. Violation text parsing and theme extraction
5. Geographic hotspot analysis by ZIP
6. Baseline model for failure prediction
7. Interpretable feature review for operational insight

## Modeling ideas
### Baseline models
- logistic regression for fail vs non-fail
- gradient boosting / LightGBM / XGBoost for tabular risk prediction

### Text methods
- regex + rules for first-pass violation grouping
- TF-IDF + linear models for outcome prediction
- topic clustering on violation narratives

### Evaluation
- prioritize precision/recall tradeoff over accuracy alone
- use time-aware validation where possible
- check leakage carefully around inspection outcomes and post-hoc signals

## Recommended dashboard views
- Overview: inspection counts, failure rate, trend lines
- Geography: ZIP-level risk map or hotspot ranking
- Facility segmentation: compare facility types and risk classes
- Violations: top themes and theme-outcome relationships
- Establishment detail: history, repeat events, recent issues
- Model / score view: ranked inspection risk list with interpretable drivers

## Original multi-agent pipeline to use
Per the original Hermes pipeline reference for data projects, use this canonical specialist flow:

```text
dataanalyst -> dataengineer -> datascientist -> bi -> reviewer
```

### Role application for this project
- `dataanalyst`
  - frame the monitoring question
  - define KPI formulas and reporting grain
  - document business rules and caveats
- `dataengineer`
  - ingest the API data
  - normalize schemas and build bronze / silver / gold tables
  - add validation and lineage notes
- `datascientist`
  - perform EDA
  - derive text features and risk features
  - build baseline predictive or scoring models
- `bi`
  - create stakeholder-facing dashboards and views
  - make the outputs drillable and readable
- `reviewer`
  - check metric consistency, leakage risk, data quality, and output usefulness

## Suggested implementation slices
1. Data source audit and API ingestion skeleton
2. Bronze table and raw snapshot strategy
3. Silver cleaning for establishments, outcomes, dates, and risk levels
4. Violation text parsing / theme extraction
5. Gold KPI marts and failure-rate views
6. EDA notebook and baseline model
7. BI dashboard or Streamlit app
8. Quality review and README polish

## Success criteria
The project is successful when:
- the pipeline can refresh the inspection dataset reproducibly
- a reviewer can trace raw inspection rows into cleaned analytical tables
- failure-rate and repeat-failure metrics are documented and reproducible
- violation text is turned into at least one usable structured analytical layer
- the dashboard answers where risk is concentrated and why
- the final repo clearly demonstrates data engineering, analysis, and product thinking

## Deliverable
A runnable local-first repo with:
- documented ingestion process
- reproducible transformed datasets
- exploratory and modeling outputs
- dashboard or analytics app
- README explaining dataset, pipeline, metrics, risks, and next steps
