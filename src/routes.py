from datetime import date, timedelta
from typing import List, Dict, Any

from fastapi import APIRouter, HTTPException
from pathlib import Path
import pandas as pd
import random
import math


api_router = APIRouter()


@api_router.get("/usage-trends")
def get_usage_trends() -> Dict[str, Any]:
    regions: List[str] = ["eastus", "westus", "westeurope", "southeastasia"]
    num_days: int = 7
    start_date: date = date.today() - timedelta(days=num_days - 1)

    series: List[Dict[str, Any]] = []
    for region_index, region in enumerate(regions):
        region_series: List[Dict[str, Any]] = []
        for offset in range(num_days):
            current_date: date = start_date + timedelta(days=offset)
            cpu_usage: float = 40.0 + (region_index * 5) + (offset * 2) + random.uniform(-5, 5)
            storage_usage: float = 60.0 + (region_index * 3) + (offset * 1.5) + random.uniform(-3, 3)
            region_series.append(
                {
                    "date": current_date.isoformat(),
                    "cpu_percent": round(cpu_usage, 2),
                    "storage_percent": round(storage_usage, 2),
                }
            )
        series.append({"region": region, "data": region_series})

    return {"regions": regions, "series": series}


@api_router.get("/forecast")
def get_forecast() -> Dict[str, Any]:
    regions: List[str] = ["eastus", "westus", "westeurope", "southeastasia"]
    horizon_days: int = 14
    start_date: date = date.today() + timedelta(days=1)

    forecasts: Dict[str, List[Dict[str, Any]]] = {}
    for region_index, region in enumerate(regions):
        region_forecast: List[Dict[str, Any]] = []
        for offset in range(horizon_days):
            current_date: date = start_date + timedelta(days=offset)
            cpu_forecast: float = (
                55.0
                + (region_index * 4)
                + (offset * 1.8)
                + 6 * math.sin(offset / 2.5)     
                + random.uniform(-3, 3)          
            )
            storage_forecast: float = (
                65.0
                + (region_index * 2.5)
                + (offset * 1.2)
                + 5 * math.cos(offset / 3)
                + random.uniform(-2, 2)
            )
            region_forecast.append(
                {
                    "date": current_date.isoformat(),
                    "cpu_percent": round(cpu_forecast, 2),
                    "storage_percent": round(storage_forecast, 2),
                }
            )
        forecasts[region] = region_forecast

    return {"horizon_days": horizon_days, "forecasts": forecasts}


def _project_root() -> Path:
    current_path = Path(__file__).resolve()
    while current_path.parent != current_path:  
        if (current_path / "data" / "processed" / "cleaned_merged.csv").exists():
            return current_path
        current_path = current_path.parent
    return Path(__file__).resolve().parents[3]


def _load_processed(limit: int | None = None) -> pd.DataFrame:
    processed_csv = _project_root() / "data" / "processed" / "cleaned_merged.csv"
    if not processed_csv.exists():
        raise HTTPException(status_code=404, detail="Processed dataset not found. Run dataprocessing.py first.")
    df = pd.read_csv(processed_csv, nrows=limit if limit and limit > 0 else None)
    rename_map = {
        "usage_cpu": "cpu_usage",
        "usage_storage": "storage",
        "resource_type": "vm_type",
        "cloud_market_demand": "market_trend",
    }
    for old, new in rename_map.items():
        if old in df.columns and new not in df.columns:
            df = df.rename(columns={old: new})
    return df


@api_router.get("/top-regions")
def get_top_regions(limit: int = 5) -> Dict[str, Any]:
    try:
        df = _load_processed()
        if "cpu_usage" not in df.columns or "region" not in df.columns:
            raise HTTPException(status_code=500, detail="Required columns not found in processed dataset.")
        grouped = (
            df.groupby("region")["cpu_usage"].sum().sort_values(ascending=False).head(max(1, limit))
        )
        return {
            "limit": max(1, limit),
            "top_regions": [{"region": r, "cpu_usage_total": float(v)} for r, v in grouped.items()],
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail={"error": str(exc)})


@api_router.get("/raw-data")
def get_raw_data(limit: int | None = None) -> Dict[str, Any]:
    try:
        df = _load_processed(limit=limit)
        return {
            "rows": len(df),
            "columns": list(df.columns),
            "data": df.to_dict(orient="records"),
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail={"error": str(exc)})

