from pathlib import Path
import pandas as pd

metadata_file = Path("data/raw/GFQA_v3/GEMStat_station_metadata.csv")
regression_file = Path("analysis/regression/station_regression_all.csv")

metadata = pd.read_csv(metadata_file, encoding="cp1252", low_memory=False)
stations = pd.read_csv(regression_file, low_memory=False)

key = "GEMS Station Number"

# Restrict inspection to stations used in the regression
relevant = metadata[
    metadata[key].isin(stations[key])
].copy()

duplicate_ids = relevant.loc[
    relevant.duplicated(key, keep=False), key
].drop_duplicates()

print("=" * 70)
print("DUPLICATE METADATA INVESTIGATION")
print("=" * 70)

print("\nDuplicate IDs affecting regression dataset:", len(duplicate_ids))

for station_id in duplicate_ids:
    group = relevant[relevant[key] == station_id]

    print("\n" + "-" * 70)
    print("STATION:", station_id)
    print("Number of metadata rows:", len(group))

    # Display fields that differ within this station's duplicate rows
    differing = [
        col for col in group.columns
        if group[col].nunique(dropna=False) > 1
    ]

    if differing:
        print("Conflicting columns:", differing)
        print(group[differing].to_string(index=False))
    else:
        print("All metadata fields are identical across duplicate rows.")

print("\nDUPLICATE INVESTIGATION COMPLETE.")
