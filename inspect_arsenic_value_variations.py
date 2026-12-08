
import pandas as pd

file_path = "data/raw/GFQA_v3/Arsenic.csv"

df = pd.read_csv(
    file_path,
    encoding="latin1",
    low_memory=False
)

# Keep total arsenic records only
arsenic = df[df["Parameter Code"] == "As-Tot"].copy()

# Identify a sample using its station, date, time and depth
sample_keys = [
    "GEMS Station Number",
    "Sample Date",
    "Sample Time",
    "Depth",
    "Parameter Code"
]

# Assign an ID to each sample group
arsenic["_group_id"] = (
    arsenic.groupby(sample_keys, dropna=False).ngroup()
)

# Count distinct reported values in each group
value_counts = (
    arsenic.groupby("_group_id")["Value"]
    .nunique(dropna=False)
)

# Select groups with more than one distinct Value
different_value_groups = value_counts[
    value_counts > 1
].index

variation_records = arsenic[
    arsenic["_group_id"].isin(different_value_groups)
].copy()

print("\nTOTAL GROUPS WITH DIFFERENT VALUES:")
print(len(different_value_groups))

print("\nTOTAL RECORDS IN THOSE GROUPS:")
print(len(variation_records))

# Display the first 10 groups, including all their records
selected_ids = list(different_value_groups[:10])

columns_to_show = [
    "GEMS Station Number",
    "Sample Date",
    "Sample Time",
    "Depth",
    "Parameter Code",
    "Analysis Method Code",
    "Value Flags",
    "Value",
    "Unit",
    "Data Quality",
    "Integrated Value",
    "Remark"
]

print("\nFIRST 10 GROUPS WITH DIFFERENT VALUES:\n")

for group_id in selected_ids:
    group = variation_records[
        variation_records["_group_id"] == group_id
    ]

    print("\n" + "=" * 75)
    print("GROUP ID:", group_id)
    print(group[columns_to_show].to_string(index=False))

# Save all records with different values for later investigation
variation_records[columns_to_show].to_csv(
    "arsenic_value_variations.csv",
    index=False
)

print("\nSaved: arsenic_value_variations.csv")
print("\nINVESTIGATION COMPLETE!")
