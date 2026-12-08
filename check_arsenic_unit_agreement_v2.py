
import pandas as pd

file_path = "arsenic_value_variations.csv"

# This file was created by pandas using UTF-8 encoding
df = pd.read_csv(file_path, encoding="utf-8-sig", low_memory=False)

df["Value"] = pd.to_numeric(df["Value"], errors="coerce")

# Normalize unit labels
df["Unit_Normalized"] = (
    df["Unit"].astype("string").str.strip().str.lower()
)

# Convert supported units to mg/L
def convert_to_mg_l(row):
    value = row["Value"]
    unit = row["Unit_Normalized"]

    if pd.isna(value) or pd.isna(unit):
        return pd.NA

    if unit == "mg/l":
        return value

    if unit in ["µg/l", "μg/l", "ug/l"]:
        return value / 1000

    return pd.NA

df["Value_mg_L"] = df.apply(convert_to_mg_l, axis=1)

sample_keys = [
    "GEMS Station Number",
    "Sample Date",
    "Sample Time",
    "Depth",
    "Parameter Code"
]

# Summarize each sample group
summary = (
    df.groupby(sample_keys, dropna=False)
    .agg(
        Source_Records=("Value", "size"),
        Numeric_Results=("Value_mg_L", "count"),
        Converted_Min=("Value_mg_L", "min"),
        Converted_Max=("Value_mg_L", "max"),
        Methods=("Analysis Method Code",
                 lambda x: "; ".join(sorted(set(x.dropna().astype(str))))),
        Units=("Unit_Normalized",
               lambda x: "; ".join(sorted(set(x.dropna().astype(str))))),
        Quality=("Data Quality",
                 lambda x: "; ".join(sorted(set(x.dropna().astype(str)))))
    )
    .reset_index()
)

summary["Difference_mg_L"] = (
    summary["Converted_Max"] - summary["Converted_Min"]
)

summary["Relative_Difference_Percent"] = (
    summary["Difference_mg_L"]
    / summary["Converted_Max"].replace(0, pd.NA)
) * 100

print("\nCORRECTED UNIT COMPARISON")
print("Sample groups:", len(summary))
print("Total source records:", len(df))
print("Groups with multiple source records:",
      (summary["Source_Records"] > 1).sum())
print("Groups with at least two numeric results:",
      (summary["Numeric_Results"] >= 2).sum())

print("\nUNIT LABELS:")
print(df["Unit_Normalized"].value_counts(dropna=False).to_string())

print("\nTOP 10 GROUPS WITH LARGEST DIFFERENCES:")

top_groups = (
    summary[summary["Numeric_Results"] >= 2]
    .sort_values("Difference_mg_L", ascending=False)
    .head(10)
)

print(top_groups.to_string(index=False))

# Print the original records for those 10 groups
print("\nORIGINAL RECORDS FOR THE TOP 10 GROUPS:")

for _, sample in top_groups.iterrows():
    mask = pd.Series(True, index=df.index)

    for key in sample_keys:
        if pd.isna(sample[key]):
            mask &= df[key].isna()
        else:
            mask &= df[key] == sample[key]

    records = df[mask]

    print("\n" + "=" * 75)
    print(
        sample["GEMS Station Number"],
        sample["Sample Date"],
        sample["Sample Time"],
        "Depth:", sample["Depth"]
    )

    columns = [
        "Analysis Method Code",
        "Value Flags",
        "Value",
        "Unit",
        "Value_mg_L",
        "Data Quality"
    ]

    print(records[columns].to_string(index=False))

# Save corrected results
summary.to_csv(
    "arsenic_variations_comparison_v2.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nSaved: arsenic_variations_comparison_v2.csv")
print("\nCORRECTED INVESTIGATION COMPLETE!")
