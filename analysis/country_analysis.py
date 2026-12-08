from pathlib import Path
import pandas as pd
from scipy.stats import spearmanr

input_file = Path(
    "analysis/regression/station_regression_with_metadata.csv"
)

output_dir = Path("analysis/regression")
data = pd.read_csv(input_file)

print("=" * 75)
print("COUNTRY-LEVEL GROUNDWATER ARSENIC ANALYSIS")
print("=" * 75)

# 1. Country-level descriptive statistics
summary = (
    data.groupby("Country Name")
    .agg(
        Stations=("GEMS Station Number", "nunique"),
        Median_As=("Arsenic", "median"),
        Mean_As=("Arsenic", "mean"),
        SD_As=("Arsenic", "std"),
        Q1_As=("Arsenic", lambda x: x.quantile(0.25)),
        Q3_As=("Arsenic", lambda x: x.quantile(0.75)),
        Median_pH=("pH", "median"),
        Median_EC=("EC", "median")
    )
    .reset_index()
    .sort_values("Stations", ascending=False)
)

summary["IQR_As"] = summary["Q3_As"] - summary["Q1_As"]

print("\nCOUNTRY SUMMARY")
print(summary.round(3).to_string(index=False))

summary.to_csv(
    output_dir / "country_arsenic_summary.csv",
    index=False
)

# 2. Within-country Spearman correlations
results = []

for country, group in data.groupby("Country Name"):
    group = group.dropna(subset=["Arsenic", "pH", "EC"])

    if len(group) < 10:
        continue

    rho_ph, p_ph = spearmanr(group["Arsenic"], group["pH"])
    rho_ec, p_ec = spearmanr(group["Arsenic"], group["EC"])

    results.append({
        "Country": country,
        "Stations": len(group),
        "As_vs_pH_rho": rho_ph,
        "As_vs_pH_p": p_ph,
        "As_vs_EC_rho": rho_ec,
        "As_vs_EC_p": p_ec
    })

correlations = pd.DataFrame(results)

print("\n" + "=" * 75)
print("WITHIN-COUNTRY SPEARMAN CORRELATIONS")
print("Only countries with at least 10 stations are included.")
print("=" * 75)

print(correlations.round(4).to_string(index=False))

correlations.to_csv(
    output_dir / "country_spearman_correlations.csv",
    index=False
)

print("\nFiles saved:")
print("- analysis/regression/country_arsenic_summary.csv")
print("- analysis/regression/country_spearman_correlations.csv")

print("\nCOUNTRY ANALYSIS COMPLETE.")
