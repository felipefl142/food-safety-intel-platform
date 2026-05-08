# Food Safety KPI Contract

Date: 2026-05-08
Canonical source: `docs/project-spec.md`
Project: `food-safety-intel-platform`

## 1. Business question
Which establishments, facility types, neighborhoods, and recurring violation patterns show elevated food-safety risk, and how should limited follow-up attention be prioritized?

## 2. Decision use
Primary decisions supported:
- prioritize establishments for closer monitoring or follow-up review
- identify facility segments with persistently elevated failure rates
- identify ZIP-level hotspots where failure concentration stays high
- identify violation themes that most often co-occur with failed inspections

Secondary decisions supported:
- compare risk by inspection type and risk class
- separate one-off failures from repeated establishment-level failure patterns
- support dashboard filtering, ranking, and historical monitoring workflows

## 3. Canonical grains
### Base event grain
- `fct_inspection`: one row per `inspection_id`
- event date: `inspection_date`
- canonical outcome field: `result_normalized`

### Supporting grains
- `dim_establishment`: one row per `establishment_id`
- `bridge_inspection_violation`: one row per `inspection_id x violation_sequence`
- `agg_food_safety_geo_daily`: one row per `inspection_date x zip`
- `agg_food_safety_facility_type_daily`: one row per `inspection_date x facility_type`
- `agg_repeat_failures_by_establishment`: one row per establishment meeting repeat-failure criteria in the active lookback window
- `establishment_repeat_failure_summary`: one row per establishment with cumulative inspection and failure history

### Allowed reporting rollups
Default dashboard rollups should aggregate from the daily or event grain into:
- day, week, month, quarter
- ZIP
- facility type
- inspection type
- normalized risk level
- violation theme
- establishment

## 4. Canonical filters and scope
Unless a view explicitly says otherwise:
- source population = all deduplicated inspection events from the Chicago Food Inspections dataset
- deduplication key = `inspection_id`
- time filter = user-selected inspection date window
- geography filter = ZIP when available; null or blank ZIP grouped as `Unknown`
- facility filter = raw `facility_type` with null grouped as `Unknown`
- outcome filter = all normalized outcomes remain in scope unless a metric explicitly restricts to `fail`, `pass`, or `pass_with_conditions`

Interpretation note:
- headline KPIs should show the full inspection population in the selected date range
- apples-to-apples operational comparisons may additionally filter to comparable inspection types, but those filters must be visible in the dashboard or report

## 5. Normalization rules
### Outcome normalization
Map raw `results` into:
- `fail`: raw result exactly `Fail`
- `pass`: raw result exactly `Pass`
- `pass_with_conditions`: raw result starting with `Pass w` or equivalent `Pass w/ Conditions`
- `other`: every other outcome, including nulls and uncommon administrative statuses

### Risk normalization
Map raw `risk` into an ordered category set:
- `high`: strings beginning with `Risk 1`
- `medium`: strings beginning with `Risk 2`
- `low`: strings beginning with `Risk 3`
- `unknown`: null, blank, or unmapped values

### Establishment identity
Canonical establishment key for v1:
- `establishment_id = md5(lower(trim(coalesce(dba_name, aka_name, 'unknown'))) || '|' || coalesce(address, ''))`

Business meaning:
- establishment tracking is location-based and name-normalized, not a legal-entity master record
- a renamed business at the same address may look like a new establishment
- the same business across multiple locations should remain separate

## 6. KPI definitions
Each KPI below is evaluated after the active date and slice filters are applied.

### 6.1 Inspection volume KPIs
`inspections`
- definition: count of distinct inspection events
- formula: `count(distinct inspection_id)`
- grain: any rollup from `fct_inspection`
- stakeholder meaning: workload and exposure volume

`unique_establishments`
- definition: count of distinct normalized establishments with at least one inspection in scope
- formula: `count(distinct establishment_id)`
- grain: any rollup from `fct_inspection` or `establishment_repeat_failure_summary`
- stakeholder meaning: breadth of monitored business footprint

`failed_inspections`
- definition: count of inspections where `result_normalized = 'fail'`
- formula: `sum(case when result_normalized = 'fail' then 1 else 0 end)`
- stakeholder meaning: hard negative outcomes requiring strongest attention

`passed_inspections`
- definition: count of inspections where `result_normalized = 'pass'`
- formula: `sum(case when result_normalized = 'pass' then 1 else 0 end)`
- stakeholder meaning: clean inspection outcomes

`conditional_pass_inspections`
- definition: count of inspections where `result_normalized = 'pass_with_conditions'`
- formula: `sum(case when result_normalized = 'pass_with_conditions' then 1 else 0 end)`
- stakeholder meaning: inspections that avoided failure but still showed issues worth monitoring

### 6.2 Risk KPIs
`failure_rate`
- definition: share of in-scope inspections resulting in failure
- formula: `failed_inspections / inspections`
- denominator rule: use `inspections`, not only standard pass/fail outcomes
- stakeholder meaning: simplest headline measure of food-safety risk concentration
- interpretation: high values can reflect tougher inspection mix, targeted enforcement, or genuinely worse compliance; always read alongside inspection type and volume

`high_risk_share`
- definition: share of in-scope inspections labeled high risk by the normalized source risk designation
- formula: `sum(case when risk_level = 'high' then 1 else 0 end) / inspections`
- stakeholder meaning: mix of inherently more sensitive establishments or inspections
- caveat: this is not an outcome metric; it describes exposure mix

`repeat_failure_count`
- definition: count of distinct establishments with at least 2 failed inspections in the active lookback window
- formula: `count(distinct establishment_id where failed_inspections_in_window >= 2)`
- default lookback rule: inherit the active report date filter; if no date filter is applied, use the full dataset available in the warehouse
- stakeholder meaning: number of businesses showing repeated failure behavior instead of a one-off event

`repeat_failure_rate`
- definition: share of inspected establishments that have repeated failures in the active lookback window
- formula: `repeat_failure_count / unique_establishments`
- denominator: distinct establishments with at least 1 inspection in the same window
- stakeholder meaning: concentration of chronic risk in the business base

### 6.3 Text and violation KPIs
`violation_mentions`
- definition: count of parsed violation rows after splitting raw `violations` text
- formula: `count(*)` from `bridge_inspection_violation`
- stakeholder meaning: total issue mentions, not unique inspections
- caveat: one inspection can contribute multiple mentions

`critical_violation_share`
- definition: share of inspections containing at least one critical or priority-like violation signal
- v1 derivation rule: inspection has critical signal when any linked violation row has `severity_hint = 'priority'`
- formula: `count(distinct inspection_id with priority violation) / inspections`
- stakeholder meaning: share of inspections with potentially more serious issues in the narrative text
- caveat: this is a heuristic until richer text classification exists

`top_violation_theme_frequency`
- definition: count or share of parsed violation mentions by `violation_theme`
- count formula: `count(*) by violation_theme`
- share formula: `count(*) by violation_theme / violation_mentions`
- stakeholder meaning: which operational problems recur most often

## 7. Repeat-failure business rules
### Canonical v1 definition
An establishment is a repeat-failure establishment when:
- it has at least 2 inspections with `result_normalized = 'fail'`
- both failures fall inside the active lookback window
- both failures resolve to the same `establishment_id`

### Reporting views
Use two repeat-failure views for different decisions:
- cumulative view: all-time repeat failures over the full warehouse history when no date filter is applied
- period view: repeat failures within the selected reporting window for trend and hotspot monitoring

### Practical interpretation
- high `repeat_failure_count` = bigger chronic-risk population
- high `repeat_failure_rate` = chronic risk is concentrated in a larger share of inspected establishments
- a segment with high failure rate but low repeat failure rate may have many isolated issues rather than persistent offenders

## 8. Required slice dimensions
The first dashboard and mart layer should support slicing by:
- inspection_date and derived month/quarter
- ZIP
- facility_type
- inspection_type
- normalized risk level
- establishment_id / establishment_name_normalized
- violation_theme
- result_normalized

Decision implication:
- no KPI should be published without enough sliceability to answer where the risk sits, what type of establishment it affects, and whether it is persistent or one-off

## 9. Downstream table contract
### `gold.agg_food_safety_geo_daily`
Required fields:
- `inspection_date`
- `zip`
- `inspections`
- `failed_inspections`
- `failure_rate`

Use:
- hotspot ranking
- trend by ZIP
- map and geographic comparison views

### `gold.agg_food_safety_facility_type_daily`
Required fields:
- `inspection_date`
- `facility_type`
- `inspections`
- `failed_inspections`
- `failure_rate`

Use:
- segment comparison
- trend by facility type
- small-multiple or ranking views

### `gold.agg_repeat_failures_by_establishment`
Required fields:
- `establishment_id`
- `establishment_name_normalized`
- `address`
- `city`
- `state`
- `zip`
- `facility_type`
- `failed_inspections`
- `first_failed_inspection_date`
- `most_recent_failed_inspection_date`

Business rule:
- one row only for establishments meeting repeat-failure criteria

### `gold.establishment_repeat_failure_summary`
Required fields:
- `establishment_id`
- `establishment_name_normalized`
- `address`
- `city`
- `state`
- `zip`
- `facility_type`
- `total_inspections`
- `failed_inspections`
- `failure_rate`
- `has_repeat_failures`
- `first_failed_inspection_date`
- `most_recent_failed_inspection_date`

Use:
- establishment leaderboard
- drill-through detail view
- chronic-risk ranking

## 10. Interpretation guardrails
Question: what does a high value mean?
- high `inspections`: more observed activity, not necessarily more danger
- high `failure_rate`: worse outcome mix, but inspect whether the segment is dominated by complaint, license, or follow-up inspections
- high `high_risk_share`: riskier inspection mix, not poor performance by itself
- high `repeat_failure_rate`: stronger evidence of persistent operational weakness
- high `violation_mentions` with low failure rate: many issues may be documented but not all issues translate into outright failure
- high `critical_violation_share`: stronger signal for serious operational concerns, but still dependent on text-parsing quality

## 11. Success criteria and acceptance checks
The KPI contract is implemented successfully when:
- every KPI in this document can be reproduced from the warehouse using documented fields and formulas
- `inspection_id` remains unique in `fct_inspection`
- outcome counts reconcile so `failed_inspections + passed_inspections + conditional_pass_inspections + other_outcomes = inspections`
- repeat-failure marts use the same `establishment_id` logic as silver models
- dashboard labels match the KPI names and meanings in this contract
- a reviewer can trace each KPI from raw source fields through silver and gold layers without undocumented transformations

## 12. Caveats
- Chicago inspection outcomes depend on inspection mix, enforcement practice, and time period; the KPIs are monitoring metrics, not causal proof
- establishment identity is a surrogate and can over-split or under-merge edge cases
- missing ZIP and risk values reduce slice precision
- violation severity in v1 is heuristic because it is derived from text patterns, not an official severity field
- trend comparisons should disclose whether the date window is calendar-based, rolling, or all-time
