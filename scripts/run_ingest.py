from __future__ import annotations

import argparse

from food_safety_intel.pipelines.ingest_food_inspections import run_ingestion


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Chicago food inspections raw ingest.")
    parser.add_argument("--limit", type=int, default=5000, help="Number of rows to request from the API.")
    args = parser.parse_args()

    frame = run_ingestion(limit=args.limit)
    print(f"ingested_rows={len(frame)}")


if __name__ == "__main__":
    main()
