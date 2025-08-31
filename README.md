
# Azure Demand Forecasting & Capacity Optimization - Backend

MILESTONE 1 :

## Overview

This backend provides a FastAPI-based service for analyzing and forecasting Azure cloud resource demand and capacity. It processes raw usage and external factor data, generates analytics, and exposes endpoints for usage trends, forecasts, and top regions.

## Features

- **Data Processing:** Cleans and merges raw Azure usage and external factors data.
- **Analytics:** Computes average daily CPU usage per region, peak demand per month, and top 5 regions by usage.
- **Visualization:** Generates plots for key metrics (saved as PNGs).
- **REST API:** Endpoints for usage trends, forecasts, top regions, and raw/processed data.
- **Configurable:** Uses Pydantic for settings and schema validation.

## Project Structure

- `data/raw/`: Raw CSVs (`azure_usage.csv`, `external_factors.csv`)
- `data/processed/`: Cleaned, merged data (`cleaned_merged.csv`)
- `src/`: Main backend code (API, data processing, analytics)
- `reports/`: EDA and analysis reports
- `scripts/`: Utility scripts
- PNG files: Generated analytics plots

## API Endpoints

- `GET /` — Health check
- `GET /api/usage-trends` — Recent CPU/Storage usage by region and date
- `GET /api/forecast` — Forecasted usage for each region
- `GET /api/top-regions` — Top regions by total CPU usage
- `GET /api/raw-data` — Access processed data

## Data Sources

- **azure_usage.csv:** Date, region, resource type, CPU/storage usage, active users
- **external_factors.csv:** Date, economic index, market demand, holidays

## Main Modules

- `dataprocessing.py`: Cleans and merges raw data
- `calculation.py`: Computes analytics and generates plots
- `routes.py`: Defines API endpoints
- `schemas.py`: Pydantic models for API responses
- `main.py`: FastAPI app entry point

## How to Run

1. **Create and activate a virtual environment**
2. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```
3. **Process data:**
   ```
   python src/dataprocessing.py
   ```
4. **Generate analytics and plots:**
   ```
   python src/calculation.py
   ```
5. **Start the API server:**
   ```
   uvicorn src.main:app --reload
   ```


## Requirements

- Python 3.10+
- See `requirements.txt` for package list (FastAPI, pandas, matplotlib, seaborn, etc.)


