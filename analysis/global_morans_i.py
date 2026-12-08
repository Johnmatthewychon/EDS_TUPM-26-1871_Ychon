import pandas as pd
import numpy as np
from pathlib import Path
from libpysal.weights import KNN
from esda.moran import Moran

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

file = Path(
    "analysis/spatial/groundwater_arsenic_spatial_data.csv"
)

data = pd.read_csv(file)

data["Arsenic"] = pd.to_numeric(
    data["Arsenic"], errors="coerce"
)

data = data[
    data["Arsenic"].notna()
    & (data["Arsenic"] > 0)
    & data["Latitude"].notna()
    & data["Longitude"].notna()
].copy()

data["log10_As"] = np.log10(data["Arsenic"])

print("=" * 75)
print("GLOBAL MORAN'S I: SPATIAL AUTOCORRELATION")
print("=" * 75)

print("\nTotal valid stations:", len(data))
print("Countries:", data["Country Name"].nunique())

# --------------------------------------------------
# 2. FUNCTION FOR MORAN'S I
# --------------------------------------------------

def calculate_moran(group, label):

    group = group.reset_index(drop=True)

    if len(group) < 20:
        print(f"\nSkipping {label}: fewer than 20 stations.")
        return None

    coordinates = group[
        ["Longitude", "Latitude"]
    ].to_numpy()

    values = group["log10_As"].to_numpy()

    # K-nearest-neighbour weights
    weights = KNN.from_array(
        coordinates,
        k=8
    )

    weights.transform = "R"

    # 999 permutations
    result = Moran(
        values,
        weights,
        permutations=999,
        two_tailed=True
    )

    print("\n" + "-" * 75)
    print("AREA:", label)
    print("-" * 75)

    print("Stations:", len(group))
    print("Moran's I:", round(result.I, 6))
    print("Expected I:", round(result.EI, 6))
    print("Permutation p-value:", round(result.p_sim, 6))
    print("Permutation z-score:", round(result.z_sim, 4))

    return {
        "Area": label,
        "Stations": len(group),
        "Morans_I": result.I,
        "Expected_I": result.EI,
        "Permutation_p": result.p_sim,
        "Permutation_z": result.z_sim
    }


# --------------------------------------------------
# 3. POOLED ANALYSIS
# --------------------------------------------------

results = []

pooled = calculate_moran(data, "All countries pooled")

if pooled:
    results.append(pooled)


# --------------------------------------------------
# 4. COUNTRY-LEVEL ANALYSIS
# --------------------------------------------------

for country, group in data.groupby("Country Name"):

    result = calculate_moran(
        group,
        country
    )

    if result:
        results.append(result)


# --------------------------------------------------
# 5. SAVE RESULTS
# --------------------------------------------------

results_df = pd.DataFrame(results)

output = Path("analysis/spatial")

output.mkdir(
    parents=True,
    exist_ok=True
)

results_df.to_csv(
    output / "morans_i_results.csv",
    index=False
)

print("\n" + "=" * 75)
print("RESULTS SAVED")
print("=" * 75)

print(output / "morans_i_results.csv")
print("\nCompleted successfully.")

