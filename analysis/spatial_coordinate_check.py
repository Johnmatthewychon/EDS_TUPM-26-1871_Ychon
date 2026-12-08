from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

input_file = Path(
    "analysis/regression/station_regression_with_metadata.csv"
)

output_dir = Path("analysis/spatial")
output_dir.mkdir(parents=True, exist_ok=True)

data = pd.read_csv(input_file)

print("=" * 75)
print("SPATIAL DATA QUALITY CHECK")
print("=" * 75)

print("\nOriginal dataset:")
print("Stations:", len(data))
print("Missing latitude:", data["Latitude"].isna().sum())
print("Missing longitude:", data["Longitude"].isna().sum())

# Convert coordinates and arsenic to numeric
for col in ["Latitude", "Longitude", "Arsenic"]:
    data[col] = pd.to_numeric(data[col], errors="coerce")

# Keep valid geographic coordinates and positive arsenic
spatial = data.dropna(
    subset=["Latitude", "Longitude", "Arsenic"]
).copy()

spatial = spatial[
    spatial["Latitude"].between(-90, 90) &
    spatial["Longitude"].between(-180, 180) &
    (spatial["Arsenic"] > 0)
].copy()

spatial["log10_As"] = np.log10(spatial["Arsenic"])

print("\nValid spatial records:")
print("Stations:", len(spatial))
print("Excluded:", len(data) - len(spatial))

print("\nCoordinate ranges:")
print("Latitude:", spatial["Latitude"].min(),
      "to", spatial["Latitude"].max())
print("Longitude:", spatial["Longitude"].min(),
      "to", spatial["Longitude"].max())

print("\nStations by country:")
print(
    spatial["Country Name"]
    .value_counts()
    .to_string()
)

print("\nArsenic concentration summary (µg/L):")
print(spatial["Arsenic"].describe().round(3).to_string())

print("\nDuplicate coordinate pairs:",
      spatial.duplicated(
          subset=["Latitude", "Longitude"]
      ).sum())

# Save validated spatial dataset
spatial.to_csv(
    output_dir / "groundwater_arsenic_spatial_data.csv",
    index=False
)

# Create global station map
plt.figure(figsize=(14, 7))

points = plt.scatter(
    spatial["Longitude"],
    spatial["Latitude"],
    c=spatial["log10_As"],
    cmap="viridis",
    s=18,
    alpha=0.75,
    edgecolors="none"
)

plt.colorbar(
    points,
    label="Log10 arsenic concentration (µg/L)"
)

plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title(
    "Groundwater Arsenic Concentrations "
    "Across Monitoring Stations"
)

plt.xlim(-180, 180)
plt.ylim(-90, 90)
plt.grid(alpha=0.25)
plt.tight_layout()

map_file = output_dir / "global_arsenic_station_map.png"
plt.savefig(map_file, dpi=300)
plt.show()

print("\nFiles saved:")
print("- analysis/spatial/groundwater_arsenic_spatial_data.csv")
print("- analysis/spatial/global_arsenic_station_map.png")

print("\nSPATIAL COORDINATE CHECK COMPLETE.")
