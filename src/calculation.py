from pathlib import Path
from typing import Tuple

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def load_data(csv_path: Path) -> pd.DataFrame:
	df = pd.read_csv(csv_path)
	required_cols = {"date", "region", "usage_cpu"}
	missing = required_cols.difference(df.columns)
	if missing:
		raise ValueError(f"Missing required columns in CSV: {missing}")
	df["date"] = pd.to_datetime(df["date"], errors="coerce")
	df = df.dropna(subset=["date", "usage_cpu", "region"]).copy()
	return df


def compute_average_daily_cpu_per_region(df: pd.DataFrame) -> pd.DataFrame:
	daily_region_mean = (
		df.groupby(["date", "region"], as_index=False)["usage_cpu"].mean()
		.rename(columns={"usage_cpu": "avg_cpu"})
	)
	return daily_region_mean


def compute_peak_demand_per_month(df: pd.DataFrame) -> pd.DataFrame:
	daily_total = (
		df.groupby("date", as_index=False)["usage_cpu"].sum()
		.rename(columns={"usage_cpu": "total_cpu"})
	)
	daily_total["month"] = daily_total["date"].dt.to_period("M").dt.to_timestamp()
	peak_monthly = (
		daily_total.groupby("month", as_index=False)["total_cpu"].max()
		.rename(columns={"total_cpu": "peak_daily_total_cpu"})
	)
	return peak_monthly


def compute_top5_regions_by_usage(df: pd.DataFrame) -> pd.DataFrame:
	region_totals = (
		df.groupby("region", as_index=False)["usage_cpu"].sum()
		.rename(columns={"usage_cpu": "total_cpu"})
		.sort_values("total_cpu", ascending=False)
	)
	return region_totals.head(5)


def plot_average_daily_cpu_per_region(daily_region_mean: pd.DataFrame, output_path: Path) -> None:
	plt.figure(figsize=(12, 6))
	sns.lineplot(
		data=daily_region_mean,
		x="date",
		y="avg_cpu",
		hue="region",
		marker=None,
		linewidth=1.5,
	)
	plt.title("Average Daily CPU Usage per Region")
	plt.xlabel("Date")
	plt.ylabel("Average CPU Usage")
	plt.legend(title="Region", loc="best", ncol=2, fontsize="small")
	plt.tight_layout()
	plt.savefig(output_path, dpi=150)
	plt.close()


def plot_peak_demand_per_month(peak_monthly: pd.DataFrame, output_path: Path) -> None:
	plt.figure(figsize=(10, 6))
	sns.barplot(data=peak_monthly, x="month", y="peak_daily_total_cpu", color="#4C78A8")
	plt.title("Peak Daily CPU Demand per Month (Total Across Regions)")
	plt.xlabel("Month")
	plt.ylabel("Peak Daily Total CPU Usage")
	plt.xticks(rotation=45, ha="right")
	plt.tight_layout()
	plt.savefig(output_path, dpi=150)
	plt.close()


def plot_top5_regions_by_usage(top5_regions: pd.DataFrame, output_path: Path) -> None:
	ordered = top5_regions.sort_values("total_cpu", ascending=True)
	plt.figure(figsize=(8, 5))
	sns.barplot(data=ordered, x="total_cpu", y="region", color="#F58518")
	plt.title("Top 5 Regions by Total CPU Usage")
	plt.xlabel("Total CPU Usage")
	plt.ylabel("Region")
	plt.tight_layout()
	plt.savefig(output_path, dpi=150)
	plt.close()


def main() -> Tuple[Path, Path, Path]:
	project_root = Path(__file__).resolve().parents[1]
	csv_path = project_root / "data" / "processed" / "cleaned_merged.csv"
	output_dir = project_root  

	if not csv_path.exists():
		raise FileNotFoundError(f"CSV not found at: {csv_path}")

	df = load_data(csv_path)

	daily_region_mean = compute_average_daily_cpu_per_region(df)
	peak_monthly = compute_peak_demand_per_month(df)
	top5_regions = compute_top5_regions_by_usage(df)

	avg_daily_png = output_dir / "avg_daily_cpu_usage_per_region.png"
	peak_monthly_png = output_dir / "peak_demand_per_month.png"
	top5_regions_png = output_dir / "top5_regions_by_usage.png"

	plot_average_daily_cpu_per_region(daily_region_mean, avg_daily_png)
	plot_peak_demand_per_month(peak_monthly, peak_monthly_png)
	plot_top5_regions_by_usage(top5_regions, top5_regions_png)

	print("Top 5 regions by usage")
	for _, row in top5_regions.iterrows():
		region = row["region"]
		total = int(row["total_cpu"]) if not pd.isna(row["total_cpu"]) else 0
		print(f"{region}: {total:,} total CPU")
	
	daily_total = df.groupby("date", as_index=False)["usage_cpu"].sum().rename(columns={"usage_cpu": "total_cpu"})
	daily_total["month"] = daily_total["date"].dt.to_period("M").dt.to_timestamp()
	idx = daily_total.groupby("month")["total_cpu"].idxmax()
	peak_with_day = daily_total.loc[idx, ["month", "date", "total_cpu"]].sort_values("month")
	print("Peak demand per month")
	for _, row in peak_with_day.iterrows():
		m = row["month"].strftime("%b %Y")
		peak_date = row["date"].date().isoformat()
		val = int(row["total_cpu"]) if not pd.isna(row["total_cpu"]) else 0
		print(f"{m}: peak {val:,} on {peak_date}")

	
	mean_per_region = (
		daily_region_mean.groupby("region", as_index=False)["avg_cpu"].mean().sort_values("avg_cpu", ascending=False)
	)
	print("Average daily CPU usage per region (mean of daily means)")
	for _, row in mean_per_region.iterrows():
		region = row["region"]
		avgv = float(row["avg_cpu"]) if not pd.isna(row["avg_cpu"]) else 0.0
		print(f"{region}: {avgv:.2f}")

	return avg_daily_png, peak_monthly_png, top5_regions_png


if __name__ == "__main__":
	paths = main()
	for p in paths:
		print(f"Saved: {p}")


