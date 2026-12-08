from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

# Directories
INPUT = Path("analysis/processed/groundwater_matched_exact.csv")
OUT = Path("analysis/figures")
OUT.mkdir(parents=True, exist_ok=True)

# Load data
df = pd.read_csv(INPUT, low_memory=False)

# Select arsenic records without censoring flags
df = df[df["As_Value Flags"].isna()].copy()

columns = [
    "As_Value_ug_L",
    "pH_Original Value",
    "EC_Original Value"
]

for col in columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=columns)

# Remove non-positive values for logarithmic visualization
df = df[df["As_Value_ug_L"] > 0].copy()

# Fair-quality subset
fair = df[df["As_Data Quality"].eq("Fair")].copy()

# =====================================================
# FIGURE 1: ARSENIC VS pH
# =====================================================
plt.figure(figsize=(9, 6))

plt.scatter(
    df["pH_Original Value"],
    df["As_Value_ug_L"],
    alpha=0.30,
    s=15
)

plt.yscale("log")
plt.xlabel("Groundwater pH")
plt.ylabel("Arsenic concentration (µg/L)")
plt.title("Groundwater Arsenic Concentration vs pH")
plt.grid(alpha=0.25)

plt.tight_layout()
plt.savefig(OUT / "arsenic_vs_ph.png", dpi=300)
plt.close()

# =====================================================
# FIGURE 2: ARSENIC VS ELECTRICAL CONDUCTIVITY
# =====================================================
plt.figure(figsize=(9, 6))

plt.scatter(
    df["EC_Original Value"],
    df["As_Value_ug_L"],
    alpha=0.30,
    s=15
)

plt.xscale("log")
plt.yscale("log")
plt.xlabel("Electrical conductivity (µS/cm)")
plt.ylabel("Arsenic concentration (µg/L)")
plt.title("Groundwater Arsenic Concentration vs Conductivity")
plt.grid(alpha=0.25)

plt.tight_layout()
plt.savefig(OUT / "arsenic_vs_conductivity.png", dpi=300)
plt.close()

# =====================================================
# FIGURE 3: ARSENIC DISTRIBUTION
# =====================================================
plt.figure(figsize=(9, 6))

plt.hist(
    df["As_Value_ug_L"],
    bins=50,
    edgecolor="black"
)

plt.xlabel("Arsenic concentration (µg/L)")
plt.ylabel("Frequency")
plt.title("Distribution of Groundwater Arsenic Concentrations")
plt.tight_layout()
plt.savefig(OUT / "arsenic_distribution.png", dpi=300)
plt.close()

# =====================================================
# STATION-LEVEL ANALYSIS
# =====================================================
station = (
    df.groupby("GEMS Station Number")
    .agg(
        Arsenic=("As_Value_ug_L", "median"),
        pH=("pH_Original Value", "median"),
        Conductivity=("EC_Original Value", "median"),
        Observations=("As_Value_ug_L", "size")
    )
    .reset_index()
)

print("\n" + "=" * 60)
print("STATION-LEVEL CORRELATION ANALYSIS")
print("=" * 60)

print("Number of stations:", len(station))

for variable in ["pH", "Conductivity"]:
    result = spearmanr(
        station["Arsenic"],
        station[variable]
    )

    print("\nArsenic vs", variable)
    print("Stations:", len(station))
    print("Spearman rho:", round(result.statistic, 4))
    print("P-value:", f"{result.pvalue:.6g}")

# Save station-level dataset
station.to_csv(
    OUT / "groundwater_station_medians.csv",
    index=False
)

# =====================================================
# FAIR-QUALITY CORRELATIONS
# =====================================================
print("\n" + "=" * 60)
print("FAIR-QUALITY STATION-LEVEL ANALYSIS")
print("=" * 60)

fair_station = (
    fair.groupby("GEMS Station Number")
    .agg(
        Arsenic=("As_Value_ug_L", "median"),
        pH=("pH_Original Value", "median"),
        Conductivity=("EC_Original Value", "median")
    )
    .reset_index()
)

for variable in ["pH", "Conductivity"]:
    result = spearmanr(
        fair_station["Arsenic"],
        fair_station[variable]
    )

    print("\nArsenic vs", variable)
    print("Stations:", len(fair_station))
    print("Spearman rho:", round(result.statistic, 4))
    print("P-value:", f"{result.pvalue:.6g}")

print("\n" + "=" * 60)
print("VISUALIZATION COMPLETE")
print("=" * 60)

print("Figures saved in:", OUT)
