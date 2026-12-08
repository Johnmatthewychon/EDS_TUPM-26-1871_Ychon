from pathlib import Path
import pandas as pd

metadata_file = Path("data/raw/GFQA_v3/GEMStat_station_metadata.csv")
regression_file = Path("analysis/regression/station_regression_all.csv")

output_dir = Path("analysis/regression")
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "station_regression_with_metadata.csv"

# Load datasets
metadata = pd.read_csv(
    metadata_file,
    encoding="cp1252",
    low_memory=False
)

stations = pd.read_csv(regression_file, low_memory=False)

key = "GEMS Station Number"

# Keep groundwater metadata only
groundwater = metadata[
    metadata["Water Type"].str.contains(
        "groundwater", case=False, na=False
    )
].copy()

# Select relevant metadata fields
metadata_columns = [
    key,
    "Country Name",
    "Station Identifier",
    "Station Narrative",
    "Main Basin",
    "Latitude",
    "Longitude",
    "Elevation",
    "Monitoring Type",
    "Date Station Opened",
    "Area of Aquifer",
    "Mean Abstraction Rate",
    "Mean Abstraction Level"
]

groundwater = groundwater[metadata_columns]

# Check uniqueness
if groundwater[key].duplicated().any():
    raise ValueError(
        "Duplicate groundwater station IDs detected. Merge cancelled."
    )

# Merge
enriched = stations.merge(
    groundwater,
    on=key,
    how="left",
    validate="one_to_one",
    indicator=True
)

print("=" * 70)
print("ENRICHED REGRESSION DATASET")
print("=" * 70)

print("\nOriginal regression rows:", len(stations))
print("Enriched dataset rows:", len(enriched))

print("\nMerge status:")
print(enriched["_merge"].value_counts().to_string())

# Remove merge indicator after validation
enriched.drop(columns="_merge", inplace=True)

# Check geographical completeness
print("\nMissing geographical information:")
for col in ["Country Name", "Latitude", "Longitude", "Main Basin"]:
    print(f"{col}: {enriched[col].isna().sum()}")

# Save
enriched.to_csv(output_file, index=False)

print("\nOutput saved to:")
print(output_file)

print("\nDataset dimensions:", enriched.shape)

print("\nCountry counts:")
print(enriched["Country Name"].value_counts().head(20).to_string())

print("\nEnrichment complete.")
