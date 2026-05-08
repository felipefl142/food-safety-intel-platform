from __future__ import annotations

import argparse

from food_safety_intel.config import get_settings
from food_safety_intel.pipelines.ingest_food_inspections import run_ingestion


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Chicago food inspections raw ingest.")
    parser.add_argument("--limit", type=int, default=5000, help="Number of rows to request from the API.")
    parser.add_argument("--offset", type=int, default=0, help="Offset for paged API reads.")
    parser.add_argument("--where", type=str, default=None, help="Optional Socrata $where filter.")
    parser.add_argument(
        "--order",
        type=str,
        default=None,
        help="Optional Socrata $order clause. Defaults to inspection_date DESC, inspection_id DESC.",
    )
    parser.add_argument(
        "--ingested-at",
        type=str,
        default=None,
        help="Optional fixed UTC timestamp for reproducible snapshots.",
    )
    args = parser.parse_args()

    frame = run_ingestion(
        limit=args.limit,
        offset=args.offset,
        where=args.where,
        order=args.order or "inspection_date DESC, inspection_id DESC",
        ingested_at=args.ingested_at,
    )
    settings = get_settings()
    manifest_path = settings.raw_export_path.with_suffix(".manifest.json")
    print(f"ingested_rows={len(frame)}")
    print(f"raw_export_path={settings.raw_export_path}")
    print(f"manifest_path={manifest_path}")


if __name__ == "__main__":
    main()
