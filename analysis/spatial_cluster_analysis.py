import pandas as pd
import numpy as np
from pathlib import Path
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

file = Path(
    "analysis/spatial/groundwater_arsenic_spatial_data.csv"
)

data = pd.read_csv(file).reset_index(drop=True)

# Convert coordinates to radians
lat = np.radians(data["Latitude"].to_numpy())
lon = np.radians(data["Longitude"].to_numpy())

# Haversine distance matrix
earth_radius_m = 6371000

dlat = lat[:, None] - lat[None, :]
dlon = lon[:, None] - lon[None, :]

a = (
    np.sin(dlat / 2) ** 2
    + np.cos(lat[:, None])
    * np.cos(lat[None, :])
    * np.sin(dlon / 2) ** 2
)

a = np.clip(a, 0, 1)

distances = (
    2 * earth_radius_m
    * np.arcsin(np.sqrt(a))
)

# Connect stations no more than 100 metres apart
adjacency = distances <= 100
np.fill_diagonal(adjacency, False)

graph = csr_matrix(adjacency.astype(int))

number_of_components, labels = connected_components(
    graph,
    directed=False
)

data["Spatial_Cluster"] = labels

# Keep clusters containing at least two stations
cluster_sizes = data.groupby("Spatial_Cluster").size()
multi_clusters = cluster_sizes[cluster_sizes >= 2]

print("=" * 75)
print("SPATIAL CLUSTER INVESTIGATION")
print("=" * 75)

print("\nTotal stations:", len(data))
print("Distance threshold: 100 metres")
print("Number of multi-station clusters:", len(multi_clusters))
print("Stations in multi-station clusters:", multi_clusters.sum())
print("Stations outside multi-station clusters:",
      len(data) - multi_clusters.sum())

summary = []

for cluster_id, size in multi_clusters.items():
    group = data[data["Spatial_Cluster"] == cluster_id]
    indices = group.index.to_numpy()

    diameter = distances[np.ix_(indices, indices)].max()

    summary.append({
        "Spatial_Cluster": cluster_id,
        "Stations": size,
        "Countries": ", ".join(sorted(group["Country Name"].unique())),
        "Diameter_m": diameter,
        "Mean_Arsenic": group["Arsenic"].mean(),
        "Median_Arsenic": group["Arsenic"].median()
    })

summary = pd.DataFrame(summary).sort_values(
    "Stations", ascending=False
)

print("\nCluster summary:")
print(summary.to_string(index=False))

# Save cluster summary and station-level assignments
summary.to_csv(
    "analysis/spatial/spatial_cluster_summary_100m.csv",
    index=False
)

data[data["Spatial_Cluster"].isin(multi_clusters.index)].to_csv(
    "analysis/spatial/spatial_cluster_stations_100m.csv",
    index=False
)

print("\nSaved:")
print("analysis/spatial/spatial_cluster_summary_100m.csv")
print("analysis/spatial/spatial_cluster_stations_100m.csv")
