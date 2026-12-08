
import pandas as pd

# Dataset locations
files = {
    "pH": "data/raw/GFQA_v3/pH.csv",
    "Conductance": "data/raw/GFQA_v3/Electrical_Conductance.csv"
}

# Fields used to identify a sample
sample_keys = [
    "GEMS Station Number",
    "Sample Date",
    "Sample Time",
    "Depth",
    "Parameter Code"
]


def investigate_dataset(name, file_path):

    print("\n" + "=" * 70)
    print(f"DATA QUALITY INVESTIGATION: {name}")
    print("=" * 70)

    # Load dataset
    print("\nLoading dataset...", flush=True)

    df = pd.read_csv(
        file_path,
        encoding="latin1",
        low_memory=False
    )

    # Classify result flags
    flags = df["Value Flags"].fillna("").astype(str).str.strip()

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

    df["Result Type"] = flags.map(classify_flag)

    # Convert measurements to numeric values
    df["Numeric Value"] = pd.to_numeric(
        df["Value"],
        errors="coerce"
    )

    # 1. Total records
    print(f"\n1. TOTAL RECORDS: {len(df):,}")

    # 2. Result types
    print("\n2. RESULT TYPES:")
    print(df["Result Type"].value_counts(dropna=False).to_string())

    # 3. Data quality
    print("\n3. DATA QUALITY:")
    print(df["Data Quality"].value_counts(dropna=False).to_string())

    # 4. Units
    print("\n4. UNITS:")
    print(df["Unit"].value_counts(dropna=False).to_string())

    # 5. Exact duplicate rows
    print("\n5. CHECKING EXACT DUPLICATES...", flush=True)

    exact_duplicates = df.duplicated().sum()

    print(f"EXACT DUPLICATE ROWS: {exact_duplicates:,}")

    # 6. Investigate repeated sample groups
    print("\n6. INVESTIGATING REPEATED SAMPLE GROUPS...", flush=True)

    summary = (
        df.groupby(sample_keys, dropna=False)
        .agg(
            Records=("Value", "size"),
            Different_Values=("Value", "nunique"),
            Numeric_Values=("Numeric Value", "count")
        )
        .reset_index()
    )

    repeated = summary[summary["Records"] > 1]

    different = summary[
        summary["Different_Values"] > 1
    ]

    print(f"Total sample groups: {len(summary):,}")
    print(f"Repeated sample groups: {len(repeated):,}")
    print(
        "Groups with different reported values: "
        f"{len(different):,}"
    )

    # 7. Display examples
    print("\n7. FIRST 10 GROUPS WITH DIFFERENT REPORTED VALUES:")

    if len(different) > 0:
        print(different.head(10).to_string(index=False))
    else:
        print("No groups with different reported values found.")

    # 8. Save investigation results
    output_file = f"{name.lower()}_group_investigation.csv"

    summary.to_csv(output_file, index=False)

    print(f"\nInvestigation saved to: {output_file}")

    print("\nCompleted:", name)
    print("=" * 70)


# Run investigation for both datasets
for name, file_path in files.items():

    try:
        investigate_dataset(name, file_path)

    except FileNotFoundError:
        print(f"\nERROR: File not found: {file_path}")

    except Exception as error:
        print(f"\nERROR while investigating {name}: {error}")

print("\nALL DATASET INVESTIGATIONS FINISHED.")
