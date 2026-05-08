from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd

from food_safety_intel.config import ensure_directories, get_settings
from food_safety_intel.io.chicago_api import ChicagoFoodInspectionsClient

DEFAULT_ORDER = "inspection_date DESC, inspection_id DESC"


def _canonical_content_sha256(rows: list[dict[str, Any]], query: dict[str, Any], dataset_id: str) -> str:
    payload = {
        "dataset_id": dataset_id,
        "query": query,
        "rows": rows,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _write_manifest(
    *,
    manifest_path: Path,
    parquet_path: Path,
    dataset_id: str,
    row_count: int,
    query: dict[str, Any],
    ingested_at: str,
    content_sha256: str,
) -> None:
    manifest = {
        "dataset_id": dataset_id,
        "row_count": row_count,
        "query": query,
        "ingested_at": ingested_at,
        "content_sha256": content_sha256,
        "parquet_sha256": _file_sha256(parquet_path),
        "parquet_path": str(parquet_path),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")


def run_ingestion(
    limit: int = 5000,
    *,
    offset: int = 0,
    where: str | None = None,
    order: str = DEFAULT_ORDER,
    ingested_at: str | None = None,
) -> pd.DataFrame:
    settings = get_settings()
    ensure_directories(settings)

    client = ChicagoFoodInspectionsClient(
        dataset_id=settings.dataset_id,
        app_token=settings.chicago_app_token,
    )
    rows = client.fetch_rows(limit=limit, offset=offset, where=where, order=order)

    effective_ingested_at = ingested_at or datetime.now(timezone.utc).isoformat()
    frame = pd.DataFrame(rows)
    frame["ingested_at"] = effective_ingested_at
    frame["source_dataset_id"] = settings.dataset_id

    settings.raw_export_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(settings.raw_export_path, index=False)

    query = {
        "limit": limit,
        "offset": offset,
        "where": where,
        "order": order,
    }
    _write_manifest(
        manifest_path=settings.raw_export_path.with_suffix(".manifest.json"),
        parquet_path=settings.raw_export_path,
        dataset_id=settings.dataset_id,
        row_count=len(frame),
        query=query,
        ingested_at=effective_ingested_at,
        content_sha256=_canonical_content_sha256(rows, query, settings.dataset_id),
    )
    return frame
