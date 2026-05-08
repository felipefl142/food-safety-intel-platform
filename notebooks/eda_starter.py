from __future__ import annotations

from pathlib import Path

import duckdb

WAREHOUSE = Path(__file__).resolve().parents[1] / "data/warehouse/food_safety.duckdb"


def main() -> None:
    if not WAREHOUSE.exists():
        raise SystemExit(f"Warehouse not found at {WAREHOUSE}. Run scripts/build_warehouse.py first.")

    con = duckdb.connect(str(WAREHOUSE), read_only=True)
    try:
        print("=== OVERVIEW ===")
        print(
            con.execute(
                """
                SELECT
                    COUNT(*) AS inspections,
                    SUM(CASE WHEN result_normalized = 'fail' THEN 1 ELSE 0 END) AS failed_inspections,
                    AVG(CASE WHEN result_normalized = 'fail' THEN 1.0 ELSE 0.0 END) AS failure_rate
                FROM silver.fct_inspection
                """
            ).df().to_string(index=False)
        )
        print()

        print("=== FACILITY TYPE FAILURE RATES ===")
        print(
            con.execute(
                """
                SELECT
                    facility_type,
                    COUNT(*) AS inspections,
                    SUM(CASE WHEN result_normalized = 'fail' THEN 1 ELSE 0 END) AS failed_inspections,
                    AVG(CASE WHEN result_normalized = 'fail' THEN 1.0 ELSE 0.0 END) AS failure_rate
                FROM silver.fct_inspection
                GROUP BY 1
                ORDER BY failed_inspections DESC, inspections DESC
                LIMIT 15
                """
            ).df().to_string(index=False)
        )
        print()

        print("=== TOP VIOLATION THEMES ===")
        print(
            con.execute(
                """
                SELECT
                    violation_theme,
                    severity_hint,
                    COUNT(*) AS mentions,
                    COUNT(DISTINCT inspection_id) AS inspections_affected
                FROM silver.bridge_inspection_violation
                GROUP BY 1, 2
                ORDER BY mentions DESC
                LIMIT 20
                """
            ).df().to_string(index=False)
        )
        print()

        print("=== REPEAT FAILURE SUMMARY ===")
        print(
            con.execute(
                """
                SELECT
                    establishment_name_normalized,
                    facility_type,
                    zip,
                    failed_inspections,
                    total_inspections,
                    failure_rate,
                    has_repeat_failures
                FROM gold.establishment_repeat_failure_summary
                ORDER BY has_repeat_failures DESC, failed_inspections DESC, total_inspections DESC
                LIMIT 20
                """
            ).df().to_string(index=False)
        )
    finally:
        con.close()


if __name__ == "__main__":
    main()
