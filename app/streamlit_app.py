from __future__ import annotations

from pathlib import Path

import duckdb
import streamlit as st

WAREHOUSE = Path("data/warehouse/food_safety.duckdb")

st.set_page_config(page_title="Food Safety Intel", layout="wide")
st.title("Food Safety Intel Platform")
st.caption("Chicago Food Inspections — working dashboard")

if not WAREHOUSE.exists():
    st.warning("Warehouse not built yet. Run `python scripts/build_warehouse.py` after ingesting raw data.")
    st.stop()


def query_df(sql: str):
    con = duckdb.connect(str(WAREHOUSE), read_only=True)
    try:
        return con.execute(sql).df()
    finally:
        con.close()


try:
    overview = query_df(
        """
        SELECT
            COUNT(*) AS inspections,
            SUM(CASE WHEN result_normalized = 'fail' THEN 1 ELSE 0 END) AS failed_inspections,
            AVG(CASE WHEN result_normalized = 'fail' THEN 1.0 ELSE 0.0 END) AS failure_rate,
            COUNT(DISTINCT md5(COALESCE(establishment_name_normalized, '') || '|' || COALESCE(address, ''))) AS establishments
        FROM silver.fct_inspection
        """
    )
    facility_daily = query_df(
        """
        SELECT
            facility_type,
            SUM(inspections) AS inspections,
            SUM(failed_inspections) AS failed_inspections,
            CASE WHEN SUM(inspections) = 0 THEN 0.0 ELSE SUM(failed_inspections) * 1.0 / SUM(inspections) END AS failure_rate
        FROM gold.agg_food_safety_facility_type_daily
        GROUP BY 1
        ORDER BY failed_inspections DESC, inspections DESC
        LIMIT 20
        """
    )
    repeat_summary = query_df(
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
        LIMIT 25
        """
    )
    violation_themes = query_df(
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
    )
    theme_fail_link = query_df(
        """
        SELECT
            v.violation_theme,
            COUNT(*) AS mentions,
            AVG(CASE WHEN f.result_normalized = 'fail' THEN 1.0 ELSE 0.0 END) AS failure_rate_when_present
        FROM silver.bridge_inspection_violation v
        JOIN silver.fct_inspection f USING (inspection_id)
        GROUP BY 1
        ORDER BY mentions DESC
        LIMIT 20
        """
    )
    geo_summary = query_df(
        """
        SELECT
            zip,
            SUM(inspections) AS inspections,
            SUM(failed_inspections) AS failed_inspections,
            CASE WHEN SUM(inspections) = 0 THEN 0.0 ELSE SUM(failed_inspections) * 1.0 / SUM(inspections) END AS failure_rate
        FROM gold.agg_food_safety_geo_daily
        WHERE zip IS NOT NULL AND zip <> 'Unknown'
        GROUP BY 1
        ORDER BY failed_inspections DESC, inspections DESC
        LIMIT 20
        """
    )
except Exception as exc:
    st.error(f"Failed to query warehouse: {exc}")
    st.stop()

row = overview.iloc[0]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Inspections", int(row["inspections"] or 0))
c2.metric("Failed inspections", int(row["failed_inspections"] or 0))
c3.metric("Failure rate", f"{(row['failure_rate'] or 0):.2%}")
c4.metric("Establishments", int(row["establishments"] or 0))

st.divider()

tab_overview, tab_repeat, tab_violations, tab_geo = st.tabs(
    ["Facility overview", "Repeat failures", "Violation themes", "Geography"]
)

with tab_overview:
    st.subheader("Facility type risk view")
    st.bar_chart(facility_daily.set_index("facility_type")[["failed_inspections", "inspections"]])
    st.dataframe(facility_daily, use_container_width=True)

with tab_repeat:
    st.subheader("Repeat-failure establishments")
    repeat_only = repeat_summary[repeat_summary["has_repeat_failures"] == True]
    if repeat_only.empty:
        st.info("No repeat-failure establishments found in the current local sample. Increase the ingest limit for more coverage.")
    else:
        st.dataframe(repeat_only, use_container_width=True)

    st.subheader("Top establishments by failed inspections")
    st.dataframe(repeat_summary, use_container_width=True)

with tab_violations:
    st.subheader("Most common violation themes")
    st.bar_chart(violation_themes.set_index("violation_theme")[["mentions"]])
    st.dataframe(violation_themes, use_container_width=True)

    st.subheader("Failure rate when theme is present")
    st.dataframe(theme_fail_link, use_container_width=True)

with tab_geo:
    st.subheader("ZIP-level failure summary")
    st.dataframe(geo_summary, use_container_width=True)
    st.caption("This starter view ranks ZIPs by failed inspections and inspection volume. A proper map layer can be added next.")
