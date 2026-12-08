import pandas as pd
from pathlib import Path

file = Path(
    "analysis/spatial/groundwater_arsenic_spatial_data.csv"
)

data = pd.read_csv(file)

duplicates = data[
    data.duplicated(
        subset=["Latitude", "Longitude"],
        keep=False
    )
].copy()

duplicates = duplicates.sort_values(
    ["Latitude", "Longitude"]
)

print("=" * 75)
print("DUPLICATE COORDINATE INVESTIGATION")
print("=" * 75)

print("\nNumber of records sharing coordinates:",
      len(duplicates))

print("\nNumber of unique duplicated coordinate pairs:",
      duplicates[["Latitude", "Longitude"]]
      .drop_duplicates().shape[0])

columns = [
    "GEMS Station Number",
    "Country Name",
    "Station Identifier",
    "Latitude",
    "Longitude",
    "Arsenic",
    "pH",
    "EC"
]

print("\nDuplicate coordinate records:")
print(duplicates[columns].to_string(index=False))

duplicates.to_csv(
    "analysis/spatial/duplicate_coordinate_stations.csv",
    index=False
)

print("\nSaved:")
print("analysis/spatial/duplicate_coordinate_stations.csv")
