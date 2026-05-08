from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

WAREHOUSE = Path("data/warehouse/food_safety.duckdb")

st.set_page_config(page_title="Food Safety Intel", layout="wide")
st.title("Food Safety Intel Platform")
st.caption("Chicago Food Inspections — starter dashboard skeleton")

if not WAREHOUSE.exists():
    st.warning("Warehouse not built yet. Run `python scripts/build_warehouse.py` after ingesting raw data.")
    st.stop()

con = duckdb.connect(str(WAREHOUSE), read_only=True)
try:
    overview = con.execute(
        """
        SELECT
            COUNT(*) AS inspections,
            SUM(CASE WHEN result_normalized = 'fail' THEN 1 ELSE 0 END) AS failed_inspections,
            AVG(CASE WHEN result_normalized = 'fail' THEN 1.0 ELSE 0.0 END) AS failure_rate
        FROM silver.fct_inspection
        """
    ).df()
    facility = con.execute(
        """
        SELECT *
        FROM gold.agg_food_safety_facility_type_daily
        ORDER BY inspection_date DESC, inspections DESC
        LIMIT 50
        """
    ).df()
except Exception as exc:
    st.error(f"Failed to query warehouse: {exc}")
    st.stop()
finally:
    con.close()

row = overview.iloc[0]
c1, c2, c3 = st.columns(3)
c1.metric("Inspections", int(row["inspections"]))
c2.metric("Failed inspections", int(row["failed_inspections"] or 0))
c3.metric("Failure rate", f"{(row['failure_rate'] or 0):.2%}")

st.subheader("Recent facility-type aggregates")
st.dataframe(facility, use_container_width=True)
