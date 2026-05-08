from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from food_safety_intel.config import ensure_directories, get_settings
from food_safety_intel.io.chicago_api import ChicagoFoodInspectionsClient


def run_ingestion(limit: int = 5000) -> pd.DataFrame:
    settings = get_settings()
    ensure_directories(settings)

    client = ChicagoFoodInspectionsClient(
        dataset_id=settings.dataset_id,
        app_token=settings.chicago_app_token,
    )
    rows = client.fetch_rows(limit=limit)

    frame = pd.DataFrame(rows)
    frame["ingested_at"] = datetime.now(timezone.utc).isoformat()
    frame["source_dataset_id"] = settings.dataset_id

    settings.raw_export_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(settings.raw_export_path, index=False)
    return frame
