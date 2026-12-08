
import pandas as pd

files = {
    "pH": "data/raw/GFQA_v3/pH.csv",
    "Conductance": "data/raw/GFQA_v3/Electrical_Conductance.csv"
}

for name, file_path in files.items():

    print("\n" + "=" * 70)
    print(f"METHOD CODE 0 INVESTIGATION: {name}")
    print("=" * 70)

    df = pd.read_csv(
        file_path,
        encoding="latin1",
        low_memory=False
    )

    methods = (
        df["Analysis Method Code"]
        .fillna("Missing")
        .astype(str)
        .str.strip()
    )

    df["Method Category"] = methods.apply(
        lambda x: "Code 0" if x == "0" else
        "Missing" if x == "Missing" else
        "Named Method"
    )

    print("\n1. RECORDS BY METHOD CATEGORY:")
    print(df["Method Category"].value_counts().to_string())

    print("\n2. DATA QUALITY BY METHOD CATEGORY:")
    print(
        pd.crosstab(
            df["Method Category"],
            df["Data Quality"],
            margins=True
        ).to_string()
    )

    print("\n3. RESULT FLAGS BY METHOD CATEGORY:")
    flags = df["Value Flags"].fillna("No Flag")

    print(
        pd.crosstab(
            df["Method Category"],
            flags,
            margins=True
        ).to_string()
    )

    print("\n4. FIRST 10 RECORDS WITH METHOD CODE 0:")

    zero_records = df[
        df["Method Category"] == "Code 0"
    ]

    columns = [
        "GEMS Station Number",
        "Sample Date",
        "Sample Time",
        "Depth",
        "Parameter Code",
        "Analysis Method Code",
        "Value Flags",
        "Value",
        "Unit",
        "Data Quality"
    ]

    print(
        zero_records[columns]
        .head(10)
        .to_string(index=False)
    )

    print(f"\nCompleted: {name}")

print("\nALL INVESTIGATIONS COMPLETED.")
