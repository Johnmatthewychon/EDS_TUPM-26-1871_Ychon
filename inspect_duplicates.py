
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw/GFQA_v3")

files = {
    "Arsenic": "Arsenic.csv",
    "pH": "pH.csv",
    "Conductance": "Electrical_Conductance.csv"
}

for name, filename in files.items():

    print("\n" + "=" * 65)
    print(f"DUPLICATE INVESTIGATION: {name}")
    print("=" * 65)

    df = pd.read_csv(
        DATA_DIR / filename,
        encoding="latin1",
        low_memory=False
    )

    # Check exact duplicate rows
    exact_duplicates = df.duplicated().sum()

    print("\nExact duplicate rows:", exact_duplicates)

    # Check duplicates using the full sample identity
    sample_key = [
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

    sample_duplicates = df.duplicated(
        subset=sample_key
    ).sum()

    print("Duplicate sample keys:", sample_duplicates)

    # Inspect repeated station/date/parameter combinations
    date_key = [
        "GEMS Station Number",
        "Sample Date",
        "Parameter Code"
    ]

    repeated = df[
        df.duplicated(date_key, keep=False)
    ].copy()

    print("\nRepeated station-date-parameter rows:",
          len(repeated))

    if not repeated.empty:
        print("\nExample repeated records:")
        print(
            repeated[sample_key]
            .head(12)
            .to_string(index=False)
        )

    if name == "Arsenic":
        print("\nCENSORED ARSENIC EXAMPLES:")
        print(
            df[df["Value Flags"] == "<"]
            [sample_key]
            .head(10)
            .to_string(index=False)
        )

print("\nDUPLICATE INVESTIGATION COMPLETE!")
