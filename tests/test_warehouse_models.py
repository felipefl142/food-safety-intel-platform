from __future__ import annotations

import os
from pathlib import Path

import duckdb
import pytest

from food_safety_intel.transforms.warehouse import build_warehouse

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_EXPORT_PATH = PROJECT_ROOT / "data/raw/food_inspections_raw.parquet"


@pytest.fixture()
def built_warehouse(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    warehouse_path = tmp_path / "food_safety.duckdb"
    monkeypatch.setenv("WAREHOUSE_PATH", str(warehouse_path))
    monkeypatch.setenv("RAW_EXPORT_PATH", str(RAW_EXPORT_PATH))

    build_warehouse()

    monkeypatch.delenv("WAREHOUSE_PATH", raising=False)
    monkeypatch.delenv("RAW_EXPORT_PATH", raising=False)
    return warehouse_path


@pytest.fixture()
def con(built_warehouse: Path):
    connection = duckdb.connect(str(built_warehouse), read_only=True)
    try:
        yield connection
    finally:
        connection.close()


def test_fct_inspection_exposes_contract_columns(con: duckdb.DuckDBPyConnection) -> None:
    columns = {
        row[0] for row in con.execute("describe silver.fct_inspection").fetchall()
    }

    assert {
        "inspection_id",
        "establishment_id",
        "establishment_name_normalized",
        "facility_type",
        "risk_level",
        "risk_raw",
        "inspection_date",
        "inspection_type",
        "result_raw",
        "result_normalized",
        "address",
        "city",
        "state",
        "zip",
        "violations",
        "ingested_at",
        "source_dataset_id",
    }.issubset(columns)


def test_fct_inspection_is_deduplicated_on_inspection_id(con: duckdb.DuckDBPyConnection) -> None:
    inspection_count, distinct_inspection_count = con.execute(
        """
        select count(*) as inspection_count, count(distinct inspection_id) as distinct_inspection_count
        from silver.fct_inspection
        """
    ).fetchone()

    assert inspection_count == distinct_inspection_count


def test_result_normalization_reconciles_to_total_inspections(con: duckdb.DuckDBPyConnection) -> None:
    inspections, failed, passed, conditional_pass, other = con.execute(
        """
        select
            count(*) as inspections,
            sum(case when result_normalized = 'fail' then 1 else 0 end) as failed,
            sum(case when result_normalized = 'pass' then 1 else 0 end) as passed,
            sum(case when result_normalized = 'pass_with_conditions' then 1 else 0 end) as conditional_pass,
            sum(case when result_normalized = 'other' then 1 else 0 end) as other
        from silver.fct_inspection
        """
    ).fetchone()

    assert failed + passed + conditional_pass + other == inspections


def test_dim_establishment_is_one_row_per_establishment_id(con: duckdb.DuckDBPyConnection) -> None:
    row_count, distinct_count = con.execute(
        """
        select count(*) as row_count, count(distinct establishment_id) as distinct_count
        from silver.dim_establishment
        """
    ).fetchone()

    assert row_count == distinct_count


def test_repeat_failure_gold_models_align(con: duckdb.DuckDBPyConnection) -> None:
    repeat_count, summary_repeat_count = con.execute(
        """
        select
            (select count(*) from gold.agg_repeat_failures_by_establishment) as repeat_count,
            (select count(*) from gold.establishment_repeat_failure_summary where has_repeat_failures) as summary_repeat_count
        """
    ).fetchone()

    assert summary_repeat_count == repeat_count


def test_repeat_failure_gold_model_matches_failure_threshold(con: duckdb.DuckDBPyConnection) -> None:
    mismatched_rows = con.execute(
        """
        with expected as (
            select establishment_id
            from silver.fct_inspection
            where result_normalized = 'fail'
            group by 1
            having count(*) >= 2
        )
        select count(*)
        from (
            select establishment_id from expected
            except
            select establishment_id from gold.agg_repeat_failures_by_establishment
        ) missing
        """
    ).fetchone()[0]

    assert mismatched_rows == 0


def test_violation_bridge_is_unique_per_inspection_and_sequence(con: duckdb.DuckDBPyConnection) -> None:
    total_rows, distinct_rows = con.execute(
        """
        select
            count(*) as total_rows,
            count(distinct inspection_id || '|' || cast(violation_sequence as varchar)) as distinct_rows
        from silver.bridge_inspection_violation
        """
    ).fetchone()

    assert total_rows == distinct_rows


def test_violation_bridge_only_contains_inspections_with_violation_text(con: duckdb.DuckDBPyConnection) -> None:
    orphan_rows = con.execute(
        """
        select count(*)
        from silver.bridge_inspection_violation v
        left join silver.fct_inspection f using (inspection_id)
        where f.violations is null or trim(f.violations) = ''
        """
    ).fetchone()[0]

    assert orphan_rows == 0


def test_gold_geo_daily_columns_and_failure_rate(con: duckdb.DuckDBPyConnection) -> None:
    columns = {
        row[0] for row in con.execute("describe gold.agg_food_safety_geo_daily").fetchall()
    }
    assert {"inspection_date", "zip", "inspections", "failed_inspections", "failure_rate"}.issubset(columns)

    mismatched_rows = con.execute(
        """
        select count(*)
        from gold.agg_food_safety_geo_daily
        where abs(failure_rate - case when inspections = 0 then 0.0 else failed_inspections * 1.0 / inspections end) > 1e-12
        """
    ).fetchone()[0]

    assert mismatched_rows == 0


def test_gold_facility_type_daily_columns_and_failure_rate(con: duckdb.DuckDBPyConnection) -> None:
    columns = {
        row[0] for row in con.execute("describe gold.agg_food_safety_facility_type_daily").fetchall()
    }
    assert {"inspection_date", "facility_type", "inspections", "failed_inspections", "failure_rate"}.issubset(columns)

    mismatched_rows = con.execute(
        """
        select count(*)
        from gold.agg_food_safety_facility_type_daily
        where abs(failure_rate - case when inspections = 0 then 0.0 else failed_inspections * 1.0 / inspections end) > 1e-12
        """
    ).fetchone()[0]

    assert mismatched_rows == 0
