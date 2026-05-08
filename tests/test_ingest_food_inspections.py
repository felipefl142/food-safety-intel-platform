from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from food_safety_intel.config import Settings
from food_safety_intel.pipelines import ingest_food_inspections


class StubChicagoClient:
    def __init__(self, rows: list[dict[str, object]]) -> None:
        self.rows = rows
        self.calls: list[dict[str, object]] = []

    def fetch_rows(
        self,
        limit: int = 1000,
        offset: int = 0,
        where: str | None = None,
        order: str | None = None,
    ) -> list[dict[str, object]]:
        self.calls.append(
            {"limit": limit, "offset": offset, "where": where, "order": order}
        )
        return self.rows


def _settings(tmp_path: Path, output_name: str) -> Settings:
    return Settings(
        project_root=tmp_path,
        dataset_id="4ijn-s7e5",
        chicago_app_token=None,
        warehouse_path=tmp_path / "data/warehouse/food_safety.duckdb",
        raw_export_path=tmp_path / f"data/raw/{output_name}",
    )


def test_run_ingestion_writes_parquet_and_manifest(monkeypatch, tmp_path: Path):
    rows = [
        {
            "inspection_id": "2636274",
            "dba_name": "Subway Sandwiches",
            "inspection_date": "2026-05-06T00:00:00.000",
            "results": "Fail",
        },
        {
            "inspection_id": "2636245",
            "dba_name": "Culver's",
            "inspection_date": "2026-05-05T00:00:00.000",
            "results": "Pass w/ Conditions",
        },
    ]
    client = StubChicagoClient(rows)
    settings = _settings(tmp_path, "food_inspections_raw.parquet")

    monkeypatch.setattr(ingest_food_inspections, "get_settings", lambda: settings)
    monkeypatch.setattr(ingest_food_inspections, "ensure_directories", lambda _: None)
    monkeypatch.setattr(
        ingest_food_inspections,
        "ChicagoFoodInspectionsClient",
        lambda dataset_id, app_token: client,
    )

    frame = ingest_food_inspections.run_ingestion(limit=2, ingested_at="2026-05-08T00:00:00+00:00")

    assert settings.raw_export_path.exists()
    assert frame["ingested_at"].tolist() == ["2026-05-08T00:00:00+00:00"] * 2
    assert frame["source_dataset_id"].tolist() == ["4ijn-s7e5"] * 2
    assert client.calls == [
        {
            "limit": 2,
            "offset": 0,
            "where": None,
            "order": "inspection_date DESC, inspection_id DESC",
        }
    ]

    manifest_path = settings.raw_export_path.with_suffix(".manifest.json")
    manifest = json.loads(manifest_path.read_text())
    parquet_frame = pd.read_parquet(settings.raw_export_path)

    assert parquet_frame.equals(frame)
    assert manifest["dataset_id"] == "4ijn-s7e5"
    assert manifest["row_count"] == 2
    assert manifest["query"] == {
        "limit": 2,
        "offset": 0,
        "where": None,
        "order": "inspection_date DESC, inspection_id DESC",
    }
    assert manifest["content_sha256"]
    assert manifest["parquet_sha256"]


def test_run_ingestion_is_reproducible_with_fixed_ingested_at(monkeypatch, tmp_path: Path):
    rows = [
        {
            "inspection_id": "2636274",
            "dba_name": "Subway Sandwiches",
            "inspection_date": "2026-05-06T00:00:00.000",
            "results": "Fail",
        },
        {
            "inspection_id": "2636245",
            "dba_name": "Culver's",
            "inspection_date": "2026-05-05T00:00:00.000",
            "results": "Pass w/ Conditions",
        },
    ]

    manifests: list[dict[str, object]] = []
    parquet_hashes: list[str] = []

    for output_name in ["snapshot_a.parquet", "snapshot_b.parquet"]:
        client = StubChicagoClient(rows)
        settings = _settings(tmp_path, output_name)

        monkeypatch.setattr(ingest_food_inspections, "get_settings", lambda settings=settings: settings)
        monkeypatch.setattr(ingest_food_inspections, "ensure_directories", lambda _: None)
        monkeypatch.setattr(
            ingest_food_inspections,
            "ChicagoFoodInspectionsClient",
            lambda dataset_id, app_token, client=client: client,
        )

        ingest_food_inspections.run_ingestion(limit=2, ingested_at="2026-05-08T00:00:00+00:00")
        manifest = json.loads(settings.raw_export_path.with_suffix(".manifest.json").read_text())
        manifests.append(manifest)
        parquet_hashes.append(manifest["parquet_sha256"])

    assert manifests[0]["content_sha256"] == manifests[1]["content_sha256"]
    assert parquet_hashes[0] == parquet_hashes[1]
