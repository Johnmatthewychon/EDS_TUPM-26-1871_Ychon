from pathlib import Path
import pandas as pd

metadata_file = Path("data/raw/GFQA_v3/GEMStat_station_metadata.csv")
regression_file = Path("analysis/regression/station_regression_all.csv")

metadata = pd.read_csv(
    metadata_file,
    encoding="cp1252",
    low_memory=False
)

stations = pd.read_csv(regression_file, low_memory=False)

key = "GEMS Station Number"

print("=" * 70)
print("STATION METADATA JOIN CHECK")
print("=" * 70)

print("\nREGRESSION DATASET")
print("Dimensions:", stations.shape)
print("Columns:")
for col in stations.columns:
    print("-", col)

print("\nMETADATA")
print("Dimensions:", metadata.shape)
print("Duplicate station IDs:", metadata[key].duplicated().sum())

print("\nSTATION ID OVERLAP")
regression_ids = set(stations[key].dropna().astype(str).str.strip())
metadata_ids = set(metadata[key].dropna().astype(str).str.strip())

matched_ids = regression_ids.intersection(metadata_ids)

print("Regression station IDs:", len(regression_ids))
print("Metadata station IDs:", len(metadata_ids))
print("Matching station IDs:", len(matched_ids))
print("Regression IDs without metadata:", len(regression_ids - metadata_ids))

print("\nWATER TYPE COUNTS IN METADATA")
print(metadata["Water Type"].value_counts(dropna=False).to_string())

print("\nGROUNDWATER STATION CHECK")
groundwater = metadata[metadata["Water Type"].str.contains(
    "groundwater", case=False, na=False
)]
print("Groundwater metadata stations:", len(groundwater))
print("Regression stations matching groundwater metadata:",
      len(regression_ids.intersection(
          set(groundwater[key].dropna().astype(str).str.strip())
      )))

print("\nJOIN CHECK COMPLETE.")
