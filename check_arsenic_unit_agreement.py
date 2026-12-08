
import pandas as pd

file_path = "arsenic_value_variations.csv"

df = pd.read_csv(file_path, encoding="latin1", low_memory=False)

# Convert values to numeric
df["Value"] = pd.to_numeric(df["Value"], errors="coerce")

# Standardize unit labels
df["Unit_Normalized"] = (
    df["Unit"].astype(str).str.strip().str.lower()
)

# Convert all supported values to mg/L
def convert_to_mg_l(row):
    value = row["Value"]
    unit = row["Unit_Normalized"]

    if pd.isna(value):
        return None

    if unit == "mg/l":
        return value

    if unit in ["µg/l", "ug/l"]:
        return value / 1000

    return None

df["Value_mg_L"] = df.apply(convert_to_mg_l, axis=1)

# Group records representing the same sampling event
sample_keys = [
    "GEMS Station Number",
    "Sample Date",
    "Sample Time",
    "Depth",
    "Parameter Code"
]

# Summarize converted values within each sample group
summary = (
    df.groupby(sample_keys, dropna=False)
    .agg(
        Record_Count=("Value_mg_L", "count"),
        Converted_Min=("Value_mg_L", "min"),
        Converted_Max=("Value_mg_L", "max"),
        Methods=("Analysis Method Code",
                 lambda x: "; ".join(sorted(set(x.dropna().astype(str))))),
        Units=("Unit_Normalized",
               lambda x: "; ".join(sorted(set(x.dropna().astype(str))))),
        Quality=("Data Quality",
                 lambda x: "; ".join(sorted(set(x.dropna().astype(str))))),
        Flags=("Value Flags",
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

print("\nUNIT CONVERSION SUMMARY")
print("Sample groups:", len(summary))
print("Groups with at least two numeric results:",
      (summary["Record_Count"] >= 2).sum())

print("\nFIRST 15 GROUPS AFTER CONVERSION:\n")
print(summary.head(15).to_string(index=False))

print("\nSUMMARY OF DIFFERENCES:")
print(summary["Difference_mg_L"].describe())

# Save converted records and comparison summary
df.to_csv("arsenic_variations_converted.csv", index=False)
summary.to_csv("arsenic_variations_comparison.csv", index=False)

print("\nSaved:")
print("- arsenic_variations_converted.csv")
print("- arsenic_variations_comparison.csv")
print("\nUNIT COMPARISON COMPLETE!")
