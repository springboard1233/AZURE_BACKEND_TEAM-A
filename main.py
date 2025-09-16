# from pathlib import Path
# from typing import Optional

# import pandas as pd
# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware

# # Absolute imports of your own modules
# from app.data_cleaning import build_cleaned_merged
# from app.feature_engineering import build_feature_engineered_csv


# # --------------------------------------------------------------------
# # FastAPI app
# # --------------------------------------------------------------------
# app = FastAPI(title="Azure Usage – Feature Engineering API")

# # Allow React dev-server and any other origins you want
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000"],  # add prod URL when deploying
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # --------------------------------------------------------------------
# # Paths to CSVs
# # --------------------------------------------------------------------
# INTERIM_PATH = Path(__file__).resolve().parents[1] / "data/interim/cleaned_merged.csv"
# PROCESSED_PATH = Path(__file__).resolve().parents[1] / "data/processed/feature_engineered.csv"


# # --------------------------------------------------------------------
# # Helpers
# # --------------------------------------------------------------------
# def df_to_records_safe(df: pd.DataFrame) -> list[dict]:
#     df = df.replace([float("inf"), float("-inf")], pd.NA)
#     records = df.to_dict(orient="records")
#     return [
#         {k: (0 if pd.api.types.is_number(v) and pd.isna(v) else (None if pd.isna(v) else v))
#          for k, v in row.items()}
#         for row in records
#     ]



# def ensure_cleaned() -> pd.DataFrame:
#     """Make sure cleaned_merged.csv exists and load it."""
#     if not INTERIM_PATH.exists():
#         build_cleaned_merged()
#     return pd.read_csv(INTERIM_PATH, parse_dates=["date"])


# def ensure_features() -> pd.DataFrame:
#     """Make sure feature_engineered.csv exists and load it."""
#     if not PROCESSED_PATH.exists():
#         build_feature_engineered_csv()
#     return pd.read_csv(PROCESSED_PATH, parse_dates=["date"])


# # --------------------------------------------------------------------
# # Routes
# # --------------------------------------------------------------------
# @app.get("/")
# def root():
#     return {"message": "✅ Azure Usage – Feature Engineering API is running!"}


# # ---------- Milestone 1 ----------
# @app.post("/api/generate-cleaned")
# def api_generate_cleaned():
#     path = build_cleaned_merged()
#     return {"message": "cleaned_merged.csv generated", "path": str(path)}


# @app.get("/api/cleaned")
# def api_get_cleaned(page: int = 1, page_size: int = 100):
#     df = ensure_cleaned()
#     start = (page - 1) * page_size
#     end = start + page_size
#     data = df_to_records_safe(df.iloc[start:end])
#     return {
#         "total": len(df),
#         "page": page,
#         "data": data
#     }


# # ---------- Milestone 2 ----------
# @app.post("/api/generate-features")
# def api_generate_features():
#     path = build_feature_engineered_csv()
#     return {"message": "feature_engineered.csv generated", "path": str(path)}


# @app.get("/api/features")
# def api_get_features(page: int = 1, page_size: int = 100,
#                      region: Optional[str] = None,
#                      start_date: Optional[str] = None,
#                      end_date: Optional[str] = None):
#     df = ensure_features()
#     if region:
#         df = df[df["region"] == region]
#     if start_date:
#         df = df[df["date"] >= pd.to_datetime(start_date)]
#     if end_date:
#         df = df[df["date"] <= pd.to_datetime(end_date)]

#     start = (page - 1) * page_size
#     end = start + page_size
#     data = df_to_records_safe(df.iloc[start:end])

#     return {
#         "total": len(df),
#         "page": page,
#         "data": data
#     }


# @app.get("/api/insights")
# def api_insights(top_n: int = 5):
#     df = ensure_features()

#     regions = df_to_records_safe(
#         df.groupby("region", dropna=False)
#           .agg(avg_utilization=("utilization_ratio", "mean"))
#           .reset_index()
#           .sort_values("avg_utilization", ascending=False)
#           .head(top_n)
#     )

#     peaks = df_to_records_safe(
#         df.groupby("date")
#           .agg(total_cpu=("usage_cpu", "sum"))
#           .reset_index()
#           .sort_values("total_cpu", ascending=False)
#           .head(5)
#     )

#     df["month_num"] = df["date"].dt.month
#     monthly = df_to_records_safe(
#         df.groupby("month_num")
#           .agg(avg_cpu=("usage_cpu", "mean"))
#           .reset_index()
#           .sort_values("month_num")
#     )

#     return {
#         "top_regions_by_utilization": regions,
#         "peak_usage_days": peaks,
#         "monthly_cpu_trend": monthly
#     }
from fastapi import FastAPI, Query
import pandas as pd
import numpy as np
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

app = FastAPI()

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all origins for now
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- CSV Path ---
CSV_PATH = Path(__file__).parent / "data" / "processed" / "feature_engineered.csv"


# --- Helper ---
def load_data():
    try:
        df = pd.read_csv(CSV_PATH, parse_dates=["date"])
        df = df[[col for col in df.columns if "_daily" not in col]]
        return df
    except FileNotFoundError:
        return pd.DataFrame()


# -------------------------------
# Features Endpoint
# -------------------------------
@app.get("/api/features")
def get_features(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1),
    region: str = Query(None),
    metric: str = Query(None),
    start_date: str = Query(None),
    end_date: str = Query(None),
):
    df = load_data()
    if df.empty:
        return JSONResponse(content={"data": [], "total": 0})

    clean_df = df.replace([np.nan, np.inf, -np.inf], None).copy()

    # Ensure datetime
    if "date" in clean_df.columns:
        clean_df["date"] = pd.to_datetime(clean_df["date"], errors="coerce")

    # Filters
    if region:
        clean_df = clean_df[clean_df["region"].str.lower() == region.lower()]
    if start_date:
        clean_df = clean_df[clean_df["date"] >= pd.to_datetime(start_date)]
    if end_date:
        clean_df = clean_df[clean_df["date"] <= pd.to_datetime(end_date)]

    if metric and metric in clean_df.columns:
        cols = ["date", "region", "resource_type", metric]
        clean_df = clean_df[cols]

    # Pagination
    start = (page - 1) * page_size
    end = start + page_size
    page_data = clean_df.iloc[start:end].copy()

    # Convert dates to string
    if "date" in page_data.columns:
        page_data["date"] = page_data["date"].astype(str)

    return JSONResponse(
        content={"data": page_data.to_dict(orient="records"), "total": len(clean_df)}
    )


# -------------------------------
# Regions Endpoint
# -------------------------------
@app.get("/api/features/regions")
def get_regions():
    df = load_data()
    if df.empty or "region" not in df.columns:
        return JSONResponse(content={"regions": []})
    regions = df["region"].dropna().unique().tolist()
    return JSONResponse(content={"regions": regions})


# -------------------------------
# Metrics Endpoint
# -------------------------------
@app.get("/api/features/metrics")
def get_metrics():
    df = load_data()
    if df.empty:
        return JSONResponse(content={"metrics": []})

    exclude_cols = [
        "date",
        "region",
        "resource_type",
        "day_of_week",
        "month",
        "quarter",
        "is_weekend",
    ]
    metrics = [col for col in df.columns if col not in exclude_cols]
    return JSONResponse(content={"metrics": metrics})


# -------------------------------
# Date Range Endpoint
# -------------------------------
@app.get("/api/features/date-range")
def get_date_range():
    df = load_data()
    if df.empty or "date" not in df.columns:
        return {"min_date": None, "max_date": None}

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    min_date = df["date"].min().date() if not df["date"].isna().all() else None
    max_date = df["date"].max().date() if not df["date"].isna().all() else None
    return {"min_date": str(min_date), "max_date": str(max_date)}


# -------------------------------
# Insights Endpoint
# -------------------------------
@app.get("/api/insights")
def get_insights():
    df = load_data()
    if df.empty:
        return JSONResponse(content={"message": "No data available"}, status_code=404)

    insights = {}

    # 1️⃣ Top regions by utilization (CPU)
    if "usage_cpu" in df.columns:
        top_regions = (
            df.groupby("region")["usage_cpu"]
            .mean()
            .sort_values(ascending=False)
            .head(5)
            .reset_index()
        )
        insights["top_regions_by_utilization"] = [
            {
                "region": row["region"],
                "avg_utilization": float(row["usage_cpu"])
                if not np.isnan(row["usage_cpu"])
                else None,
            }
            for _, row in top_regions.iterrows()
        ]

    # 2️⃣ Peak usage days
    if "usage_cpu" in df.columns:
        daily_cpu = df.groupby("date")["usage_cpu"].sum().reset_index()
        peak_days = daily_cpu.sort_values("usage_cpu", ascending=False).head(5)
        insights["peak_usage_days"] = [
            {
                "date": str(row["date"]),
                "total_cpu": float(row["usage_cpu"])
                if not np.isnan(row["usage_cpu"])
                else None,
            }
            for _, row in peak_days.iterrows()
        ]

    # 3️⃣ Monthly CPU trend
    if "usage_cpu" in df.columns:
        df["month_num"] = df["date"].dt.to_period("M").astype(str)
        monthly = df.groupby("month_num")["usage_cpu"].mean().reset_index()
        insights["monthly_cpu_trend"] = [
            {
                "month_num": row["month_num"],
                "avg_cpu": float(row["usage_cpu"])
                if not np.isnan(row["usage_cpu"])
                else None,
            }
            for _, row in monthly.iterrows()
        ]

    # 4️⃣ Correlation matrix
    numeric_cols = df.select_dtypes(include=["float64", "int64"]).columns
    if not numeric_cols.empty:
        corr = df[numeric_cols].corr().round(3)
        insights["correlations"] = {
            col: {
                k: (None if np.isnan(v) else float(v))
                for k, v in corr[col].items()
            }
            for col in corr.columns
        }

    # 5️⃣ Precompute chart data for frontend
    insights["chart_data"] = {
        "day_of_week_stats": df.groupby("day_of_week")["usage_cpu"]
        .agg(["min", "median", "max"])
        .reset_index()
        .to_dict(orient="records"),
        "regional_stats": df.groupby("region")["usage_cpu"]
        .agg(["min", "median", "max"])
        .reset_index()
        .to_dict(orient="records"),
        "peak_usage": df.groupby("region")["usage_cpu"].max().reset_index().rename(columns={"usage_cpu": "cpu_peak"}).to_dict(orient="records"),
        "seasonality": df.groupby(df["date"].dt.to_period("M"))["usage_cpu"].mean().reset_index().rename(columns={"date":"month", "usage_cpu":"cpu_usage"}).to_dict(orient="records"),
        "time_series": df[["date", "region", "usage_cpu"]].copy().to_dict(orient="records"),
        "comparison": df[["region", "cpu_before", "cpu_after"]].copy().to_dict(orient="records") if "cpu_before" in df.columns and "cpu_after" in df.columns else []
    }

    return JSONResponse(content=jsonable_encoder(insights))


# -------------------------------
# Debug Endpoints (Optional)
# -------------------------------
@app.get("/api/debug-features")
def debug_features():
    df = load_data()
    return JSONResponse(content=df.head(10).to_dict(orient="records"))

@app.get("/api/debug-insights")
def debug_insights():
    df = load_data()
    return JSONResponse(content={"message": "Use /api/insights for full insights", "rows": len(df)})
