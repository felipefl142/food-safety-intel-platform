from __future__ import annotations

from pathlib import Path

import duckdb

from food_safety_intel.config import ensure_directories, get_settings


def _duckdb_literal(path: Path) -> str:
    return str(path).replace("'", "''")

MODEL_ORDER = [
    "sql/bronze/bronze_food_inspections_raw.sql",
    "sql/silver/fct_inspection.sql",
    "sql/silver/dim_establishment.sql",
    "sql/silver/bridge_inspection_violation.sql",
    "sql/gold/agg_food_safety_facility_type_daily.sql",
    "sql/gold/agg_food_safety_geo_daily.sql",
    "sql/gold/agg_repeat_failures_by_establishment.sql",
    "sql/gold/establishment_repeat_failure_summary.sql",
]


def build_warehouse() -> None:
    settings = get_settings()
    ensure_directories(settings)
    settings.warehouse_path.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(str(settings.warehouse_path))
    try:
        con.execute(f"CREATE SCHEMA IF NOT EXISTS bronze;")
        con.execute(f"CREATE SCHEMA IF NOT EXISTS silver;")
        con.execute(f"CREATE SCHEMA IF NOT EXISTS gold;")
        raw_path = _duckdb_literal(settings.raw_export_path)
        con.execute(
            f"CREATE OR REPLACE VIEW raw_food_inspections AS SELECT * FROM read_parquet('{raw_path}')"
        )

        for rel_path in MODEL_ORDER:
            sql_path = settings.project_root / rel_path
            sql_text = Path(sql_path).read_text()
            con.execute(sql_text)
    finally:
        con.close()
