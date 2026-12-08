
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw/GFQA_v3")

files = {
    "ARSENIC": "Arsenic.csv",
    "PH": "pH.csv",
    "CONDUCTANCE": "Electrical_Conductance.csv"
}

columns = [
    "GEMS Station Number",
    "Sample Date",
    "Parameter Code",
    "Value Flags",
    "Value",
    "Unit",
    "Data Quality"
]

for name, filename in files.items():

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    df = pd.read_csv(
        DATA_DIR / filename,
        encoding="latin1",
        usecols=columns,
        low_memory=False
    )

    print("\nPARAMETER CODES:")
    print(df["Parameter Code"].value_counts().head(20))

    print("\nUNITS:")
    print(df["Unit"].value_counts(dropna=False))

    print("\nVALUE FLAGS:")
    print(df["Value Flags"].value_counts(dropna=False).head(10))

    print("\nDATA QUALITY:")
    print(df["Data Quality"].value_counts(dropna=False))

    duplicates = df.duplicated(
        subset=[
            "GEMS Station Number",
            "Sample Date",
            "Parameter Code"
        ]
    ).sum()

    print("\nDUPLICATE RECORDS:")
    print(duplicates)

    if name == "ARSENIC":
        print("\nARSENIC EXAMPLE RECORDS:")
        print(
            df[df["GEMS Station Number"] == "ARG00014"]
            .head(10)
            .to_string(index=False)
        )

print("\nDATA QUALITY INSPECTION COMPLETE!")
