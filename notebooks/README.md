# Notebooks / Analysis Starters

Date: 2026-05-08

This folder contains starter analysis assets for the food-safety-intel-platform project.

## Current starter
- `eda_starter.py` — a lightweight analysis script that queries the DuckDB warehouse and prints:
  - overall inspection summary
  - facility-type failure rates
  - top violation themes
  - repeat-failure establishment summary

## Run it
From the project root:

```bash
. .venv/bin/activate
python notebooks/eda_starter.py
```

## Why script first instead of a `.ipynb`
For the overnight push to a working project, a plain Python starter is easier to run, version, review, and automate. It can be converted into a Jupyter notebook later once the analysis stabilizes.

## Next notebook candidates
- `eda_violation_patterns.ipynb`
- `eda_repeat_failures.ipynb`
- `baseline_failure_model.ipynb`
- `zip_hotspot_analysis.ipynb`
