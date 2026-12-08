
import pandas as pd

file_path = "data/raw/GFQA_v3/Arsenic.csv"

df = pd.read_csv(
    file_path,
    encoding="latin1",
    low_memory=False
)

# Focus on total arsenic
arsenic = df[df["Parameter Code"] == "As-Tot"].copy()

# Identify repeated sample groups
sample_keys = [
    "GEMS Station Number",
    "Sample Date",
    "Sample Time",
    "Depth",
    "Parameter Code",
    "Analysis Method Code",
    "Value Flags",
    "Value",
    "Unit"
]

# Count records for each sample key
counts = (
    arsenic.groupby(sample_keys, dropna=False)
    .size()
    .reset_index(name="Record Count")
)

repeated = counts[counts["Record Count"] > 1]

print("\nTOTAL As-Tot RECORDS:", len(arsenic))
print("REPEATED SAMPLE GROUPS:", len(repeated))
print(
    "EXTRA REPEATED ROWS:",
    (repeated["Record Count"] - 1).sum()
)

print("\nEXAMPLES OF REPEATED As-Tot GROUPS:")
print(repeated.head(15).to_string(index=False))

# Check records with different values at the same station,
# date, time and depth.
comparison_keys = [
    "GEMS Station Number",
    "Sample Date",
    "Sample Time",
    "Depth",
    "Parameter Code"
]

variation = (
    arsenic.groupby(comparison_keys, dropna=False)["Value"]
    .nunique(dropna=False)
    .reset_index(name="Different Values")
)

variation = variation[variation["Different Values"] > 1]

print("\nSAMPLE GROUPS WITH DIFFERENT VALUES:")
print("Number of groups:", len(variation))
print(variation.head(15).to_string(index=False))

print("\nINVESTIGATION COMPLETE!")
