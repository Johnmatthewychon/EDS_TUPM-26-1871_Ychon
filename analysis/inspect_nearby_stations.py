import pandas as pd
import numpy as np
from pathlib import Path
from scipy.spatial.distance import cdist

file = Path(
    "analysis/spatial/groundwater_arsenic_spatial_data.csv"
)

data = pd.read_csv(file).reset_index(drop=True)

# Convert latitude and longitude to approximate local distances.
# At this scale, this is sufficient for identifying nearby stations.
lat = np.radians(data["Latitude"].to_numpy())
lon = np.radians(data["Longitude"].to_numpy())

earth_radius_km = 6371.0

lat0 = np.mean(lat)

x = earth_radius_km * lon * np.cos(lat0)
y = earth_radius_km * lat

coordinates = np.column_stack([x, y])

distances = cdist(coordinates, coordinates)

# Keep only unique station pairs within 100 metres.
pairs = []

for i in range(len(data)):
    for j in range(i + 1, len(data)):
        distance_m = distances[i, j] * 1000

        if distance_m <= 100:
            pairs.append({
                "Station_1": data.loc[i, "GEMS Station Number"],
                "Country_1": data.loc[i, "Country Name"],
                "Arsenic_1": data.loc[i, "Arsenic"],
                "Station_2": data.loc[j, "GEMS Station Number"],
                "Country_2": data.loc[j, "Country Name"],
                "Arsenic_2": data.loc[j, "Arsenic"],
                "Distance_m": distance_m
            })

nearby = pd.DataFrame(pairs)

print("=" * 75)
print("NEAR-DUPLICATE SPATIAL COORDINATE INVESTIGATION")
print("=" * 75)

print("\nDistance threshold: 100 metres")
print("Total stations:", len(data))
print("Nearby station pairs:", len(nearby))

if len(nearby) > 0:
    print("\nNearby pairs by country:")
    print(
        nearby.groupby("Country_1").size()
        .sort_values(ascending=False)
    )

    print("\nClosest 30 station pairs:")
    print(
        nearby.sort_values("Distance_m")
        .head(30)
        .to_string(index=False)
    )

nearby.to_csv(
    "analysis/spatial/nearby_station_pairs_100m.csv",
    index=False
)

print("\nSaved:")
print("analysis/spatial/nearby_station_pairs_100m.csv")
