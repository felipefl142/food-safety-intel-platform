# Kanban Pipeline

Date: 2026-05-08

## Canonical project pipeline
This project uses the original data-project profile sequence from the Hermes reference:

```text
dataanalyst -> dataengineer -> datascientist -> bi -> reviewer
```

## Why this pipeline fits this project
The Chicago Food Inspections project naturally moves from framing and KPI definition into reliable ingestion/modeling, then into analysis/modeling work, then into dashboard delivery, and finally through a quality gate.

## Role responsibilities
### 1. `dataanalyst`
Owns:
- business question framing
- KPI formulas
- reporting grain
- business rules and caveats
- success criteria

Outputs:
- project framing doc
- metric dictionary
- reporting contract for downstream tables

### 2. `dataengineer`
Owns:
- source extraction from the API
- raw snapshots
- bronze / silver / gold model skeletons
- data contracts and validation
- lineage and reproducibility notes

Outputs:
- ingestion code
- DuckDB models
- warehouse build scripts

### 3. `datascientist`
Owns:
- exploratory analysis
- violation text feature ideas
- baseline risk model or scoring logic
- evaluation methodology
- leakage review from a modeling perspective

Outputs:
- notebooks or analysis scripts
- feature proposals
- baseline model artifacts / reports

### 4. `bi`
Owns:
- stakeholder-facing dashboard design
- semantic clarity of KPIs in the app
- comparison views, drill paths, and layout decisions
- executive-readable reporting layer

Outputs:
- dashboard views
- chart layout and filter design
- metric presentation choices

### 5. `reviewer`
Owns:
- metric consistency checks
- business-rule drift checks
- data quality and edge-case review
- risk / leakage / usability review
- final approval gate

Outputs:
- review findings with severity
- acceptance / block decision

## Suggested Kanban task graph
```text
T1  dataanalyst   define KPI contract and reporting grain
T2  dataengineer  build raw ingest + bronze model                 parents: T1
T3  dataengineer  build silver + gold starter marts               parents: T2
T4  datascientist run EDA + propose risk features                 parents: T3
T5  bi            build dashboard skeleton                        parents: T3
T6  bi            integrate data-science outputs into dashboard   parents: T4, T5
T7  reviewer      full quality review                             parents: T3, T4, T6
```

## Example task titles
- `define food-safety KPI contract`
- `ingest chicago food inspections raw data`
- `build starter inspection warehouse models`
- `analyze failure patterns and risk features`
- `build food-safety dashboard shell`
- `review food-safety project scaffold`

## Example orchestrator notes
- Keep the warehouse build on the critical path before dashboard or modeling polish.
- Allow `bi` work to start once gold marts are available, even if modeling is still in progress.
- Use `reviewer` as a true gate, not a rubber stamp.
- If the reviewer blocks implementation, create a fresh correction task assigned to the relevant specialist instead of trying to fix inside the orchestrator lane.

## Suggested board/workspace naming
- Board: `food-safety-intel-platform`
- Workspace / tenant prefix: `chicago-food-safety`

## Completion rule
The scaffold milestone is done only when these are true:
- raw ingestion runs locally
- DuckDB warehouse build succeeds
- dashboard launches
- docs explain architecture and next steps
- reviewer signs off on metric clarity and implementation usefulness
