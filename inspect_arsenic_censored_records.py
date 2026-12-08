
import pandas as pd

file_path = "arsenic_value_variations.csv"

df = pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    low_memory=False
)

# Normalize flags without changing the original column
df["Flag_Normalized"] = (
    df["Value Flags"]
    .fillna("")
    .astype(str)
    .str.strip()
)

# Classify records
def classify_flag(flag):
    if flag == "":
        return "Uncensored"
    elif flag == "<":
        return "Below reporting limit"
    elif flag == ">":
        return "Above reporting limit"
    elif flag == "~":
        return "Approximate"
    else:
        return "Other"

df["Result_Type"] = df["Flag_Normalized"].apply(classify_flag)

print("\n1. RECORD COUNTS BY RESULT TYPE")
print(df["Result_Type"].value_counts(dropna=False).to_string())

print("\n2. COUNTS BY RESULT TYPE AND DATA QUALITY")
print(
    pd.crosstab(
        df["Result_Type"],
        df["Data Quality"],
        dropna=False
    ).to_string()
)

sample_keys = [
    "GEMS Station Number",
    "Sample Date",
    "Sample Time",
    "Depth",
    "Parameter Code"
]

# Summarize the result types within each sampling event
group_summary = (
    df.groupby(sample_keys, dropna=False)
    .agg(
        Total_Records=("Value", "size"),
        Uncensored=("Result_Type",
                    lambda x: (x == "Uncensored").sum()),
        Below_Limit=("Result_Type",
                     lambda x: (x == "Below reporting limit").sum()),
        Above_Limit=("Result_Type",
                    lambda x: (x == "Above reporting limit").sum()),
        Approximate=("Result_Type",
                     lambda x: (x == "Approximate").sum()),
        Different_Values=("Value",
                          lambda x: x.nunique(dropna=False))
    )
    .reset_index()
)

print("\n3. GROUPS CONTAINING BOTH CENSORED AND UNCENSORED RESULTS")

mixed = group_summary[
    (group_summary["Uncensored"] > 0) &
    (group_summary["Below_Limit"] > 0)
]

print("Number of mixed groups:", len(mixed))
print(mixed.head(15).to_string(index=False))

print("\n4. GROUPS CONTAINING ONLY CENSORED RESULTS")

only_censored = group_summary[
    (group_summary["Uncensored"] == 0) &
    (group_summary["Below_Limit"] > 0)
]

print("Number of groups:", len(only_censored))
print(only_censored.head(15).to_string(index=False))

print("\n5. EXACT DUPLICATE SOURCE ROWS")

# Check exact duplicates across all original columns
original_columns = [
    col for col in df.columns
    if col not in ["Flag_Normalized", "Result_Type"]
]

print(
    "Exact duplicate rows:",
    df.duplicated(subset=original_columns).sum()
)

# Save investigation outputs
df.to_csv(
    "arsenic_censored_classification.csv",
    index=False,
    encoding="utf-8-sig"
)

group_summary.to_csv(
    "arsenic_censored_group_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nSaved:")
print("- arsenic_censored_classification.csv")
print("- arsenic_censored_group_summary.csv")
print("\nCENSORED DATA INVESTIGATION COMPLETE!")
