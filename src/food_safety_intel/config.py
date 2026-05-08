from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    project_root: Path
    dataset_id: str
    chicago_app_token: str | None
    warehouse_path: Path
    raw_export_path: Path


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def get_settings() -> Settings:
    project_root = get_project_root()
    dataset_id = os.getenv("CHICAGO_DATASET_ID", "4ijn-s7e5")
    warehouse_path = project_root / os.getenv(
        "WAREHOUSE_PATH", "data/warehouse/food_safety.duckdb"
    )
    raw_export_path = project_root / os.getenv(
        "RAW_EXPORT_PATH", "data/raw/food_inspections_raw.parquet"
    )

    return Settings(
        project_root=project_root,
        dataset_id=dataset_id,
        chicago_app_token=os.getenv("CHICAGO_APP_TOKEN"),
        warehouse_path=warehouse_path,
        raw_export_path=raw_export_path,
    )


def ensure_directories(settings: Settings) -> None:
    for rel in [
        "data/raw",
        "data/bronze",
        "data/silver",
        "data/gold",
        "data/warehouse",
        "data/logs",
        "notebooks",
    ]:
        (settings.project_root / rel).mkdir(parents=True, exist_ok=True)
