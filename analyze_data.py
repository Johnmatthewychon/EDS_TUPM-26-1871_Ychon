from pathlib import Path
import pandas as pd

data_dir = Path("data/raw/GFQA_v3")
report_dir = Path("reports")
report_dir.mkdir(exist_ok=True)

files = [
    "Arsenic.csv", "Cadmium.csv", "Chromium.csv",
    "Copper.csv", "Iron.csv", "Lead.csv",
    "Manganese.csv", "Mercury.csv", "Nickel.csv",
    "Zinc.csv", "pH.csv"
]

results = []

for filename in files:
    path = data_dir / filename

    if not path.exists():
        print(f"Missing: {filename}")
        continue

    try:
        df = pd.read_csv(
            path,
            encoding="latin1",
            usecols=[
                "GEMS Station Number",
                "Sample Date",
                "Value",
                "Unit"
            ],
            low_memory=False
        )

        df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
        df["Sample Date"] = pd.to_datetime(df["Sample Date"], errors="coerce")

        for unit, group in df.groupby("Unit", dropna=False):
            values = group["Value"].dropna()

            results.append({
                "Dataset": filename.replace(".csv", ""),
                "Unit": str(unit),
                "Total Records": len(group),
                "Valid Values": len(values),
                "Stations": group["GEMS Station Number"].nunique(),
                "Earliest Date": group["Sample Date"].min(),
                "Latest Date": group["Sample Date"].max(),
                "Minimum": values.min() if len(values) else None,
                "Average": values.mean() if len(values) else None,
                "Maximum": values.max() if len(values) else None
            })

        print(f"Processed: {filename}")

    except Exception as e:
        print(f"Error in {filename}: {e}")

summary = pd.DataFrame(results)
summary.to_csv(report_dir / "water_quality_summary.csv", index=False)

print("\nAnalysis completed.")
print("Report saved: reports/water_quality_summary.csv")
print("Total summary rows:", len(summary))
