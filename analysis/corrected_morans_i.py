import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.neighbors import BallTree
from libpysal.weights import W
from esda.moran import Moran

# --------------------------------------------------
# 1. LOAD AND VALIDATE DATA
# --------------------------------------------------

file = Path(
    "analysis/spatial/groundwater_arsenic_spatial_data.csv"
)

data = pd.read_csv(file)

for col in ["Latitude", "Longitude", "Arsenic"]:
    data[col] = pd.to_numeric(data[col], errors="coerce")

data = data.dropna(
    subset=["Latitude", "Longitude", "Arsenic", "Country Name"]
).copy()

data = data[
    (data["Arsenic"] > 0)
    & data["Latitude"].between(-90, 90)
    & data["Longitude"].between(-180, 180)
].copy().reset_index(drop=True)

data["log10_As"] = np.log10(data["Arsenic"])

K = 8
PERMUTATIONS = 999

print("=" * 75)
print("CORRECTED MORAN'S I: HAVERSINE KNN")
print("=" * 75)

print("Total stations:", len(data))
print("Countries:", data["Country Name"].nunique())
print("Nearest neighbours:", K)
print("Permutations:", PERMUTATIONS)


# --------------------------------------------------
# 2. BUILD GREAT-CIRCLE KNN WEIGHTS
# --------------------------------------------------

def build_country_block_weights(frame):

    neighbors = {
        int(i): [] for i in range(len(frame))
    }

    for country, group in frame.groupby("Country Name"):

        ids = group.index.to_numpy()

        # BallTree Haversine expects [latitude, longitude]
        # in radians.
        coords = np.radians(
            group[["Latitude", "Longitude"]].to_numpy()
        )

        k_country = min(K, len(group) - 1)

        if k_country < 1:
            continue

        tree = BallTree(coords, metric="haversine")

        _, indices = tree.query(
            coords,
            k=k_country + 1
        )

        for row_position, global_id in enumerate(ids):

            # First result is the station itself.
            nearest = indices[row_position, 1:]

            neighbors[int(global_id)] = [
                int(ids[j]) for j in nearest
            ]

    weights = W(
        neighbors,
        id_order=list(range(len(frame)))
    )

    weights.transform = "R"

    return weights


# --------------------------------------------------
# 3. MORAN'S I AND TWO-SIDED PERMUTATION TEST
# --------------------------------------------------

def calculate_moran(frame, label, weights):

    values = frame["log10_As"].to_numpy()

    result = Moran(
        values,
        weights,
        permutations=PERMUTATIONS
    )

    # Explicit two-sided permutation p-value.
    simulated = result.sim

    simulated_center = np.mean(simulated)

    observed_deviation = abs(
        result.I - simulated_center
    )

    simulated_deviation = np.abs(
        simulated - simulated_center
    )

    p_two_sided = (
        np.sum(simulated_deviation >= observed_deviation) + 1
    ) / (len(simulated) + 1)

    print("\n" + "-" * 75)
    print("AREA:", label)
    print("-" * 75)

    print("Stations:", len(frame))
    print("Moran's I:", round(result.I, 6))
    print("Expected I:", round(result.EI, 6))
    print("Two-sided permutation p:", round(p_two_sided, 6))
    print("Permutation z-score:", round(result.z_sim, 4))

    return {
        "Area": label,
        "Stations": len(frame),
        "Morans_I": result.I,
        "Expected_I": result.EI,
        "Two_sided_permutation_p": p_two_sided,
        "Permutation_z": result.z_sim
    }


# --------------------------------------------------
# 4. POOLED ANALYSIS, WITHIN-COUNTRY NEIGHBOURS
# --------------------------------------------------

results = []

pooled_weights = build_country_block_weights(data)

pooled_result = calculate_moran(
    data,
    "All countries pooled (within-country neighbours)",
    pooled_weights
)

results.append(pooled_result)


# --------------------------------------------------
# 5. COUNTRY-SPECIFIC ANALYSIS
# --------------------------------------------------

for country, group in data.groupby("Country Name"):

    group = group.reset_index(drop=True)

    if len(group) < 20:
        print(
            f"\nSkipping {country}: "
            "fewer than 20 stations."
        )
        continue

    country_frame = group.copy()
    country_frame.index = range(len(country_frame))

    # A single-country frame is treated as one group.
    coords = np.radians(
        country_frame[["Latitude", "Longitude"]].to_numpy()
    )

    k_country = min(K, len(country_frame) - 1)

    tree = BallTree(coords, metric="haversine")

    _, indices = tree.query(
        coords,
        k=k_country + 1
    )

    neighbors = {
        i: [int(j) for j in indices[i, 1:]]
        for i in range(len(country_frame))
    }

    weights = W(
        neighbors,
        id_order=list(range(len(country_frame)))
    )

    weights.transform = "R"

    result = calculate_moran(
        country_frame,
        country,
        weights
    )

    results.append(result)


# --------------------------------------------------
# 6. SAVE OUTPUT
# --------------------------------------------------

output = Path("analysis/spatial")
output.mkdir(parents=True, exist_ok=True)

results_df = pd.DataFrame(results)

results_df.to_csv(
    output / "morans_i_haversine_results.csv",
    index=False
)

print("\n" + "=" * 75)
print("CORRECTED ANALYSIS COMPLETE")
print("=" * 75)

print(
    "Saved:",
    output / "morans_i_haversine_results.csv"
)

