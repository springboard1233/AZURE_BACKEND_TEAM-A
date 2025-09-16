import pandas as pd
from data_processing.feature_engineering import load_features

def get_insights():
    df = load_features()

    # --- Top regions by CPU utilization ---
    top_regions = (
        df.groupby('region')['utilization_ratio']
        .mean()
        .reset_index()
        .sort_values('utilization_ratio', ascending=False)
    )
    top_regions_list = [
        {"region": r, "avg_utilization": u} 
        for r, u in zip(top_regions['region'], top_regions['utilization_ratio'])
    ][:5]

    # --- Peak CPU usage days ---
    peak_days = (
        df.groupby('date')['usage_cpu'].sum()
        .reset_index()
        .sort_values('usage_cpu', ascending=False)
    )
    peak_days_list = [
        {"date": str(d.date()), "total_cpu": u} 
        for d, u in zip(peak_days['date'], peak_days['usage_cpu'])
    ][:5]

    # --- Monthly CPU trend ---
    monthly = df.groupby(df['date'].dt.month)['usage_cpu'].mean().reset_index()
    monthly_list = [
        {"month_num": int(row['date']), "avg_cpu": float(row['usage_cpu'])}
        for _, row in monthly.iterrows()
    ]

    # --- External factors impact (mocked example) ---
    # Replace with real integration of weather/outage/pricing
    factors = [
        {"factor": "Weather (rain)", "correlation_cpu": 0.3},
        {"factor": "Power outage", "correlation_cpu": -0.2},
        {"factor": "Price changes", "correlation_cpu": 0.15},
    ]

    return {
        "top_regions_by_utilization": top_regions_list,
        "peak_usage_days": peak_days_list,
        "monthly_cpu_trend": monthly_list,
        "external_factors_impact": factors
    }
