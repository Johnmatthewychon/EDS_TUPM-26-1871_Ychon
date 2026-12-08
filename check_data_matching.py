
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw/GFQA_v3")

files = {
    "Arsenic": DATA_DIR / "Arsenic.csv",
    "pH": DATA_DIR / "pH.csv",
    "Conductance": DATA_DIR / "Electrical_Conductance.csv"
}

datasets = {}

for name, path in files.items():
    print(f"\n{'=' * 50}")
    print(f"CHECKING: {name}")
    print("=" * 50)

    df = pd.read_csv(path, encoding="latin1")

    df["Sample Date"] = pd.to_datetime(
        df["Sample Date"], errors="coerce"
    )

    df["Value"] = pd.to_numeric(
        df["Value"], errors="coerce"
    )

    df = df.dropna(
        subset=["GEMS Station Number", "Sample Date", "Value"]
    )

    datasets[name] = df

    print("Valid measurements:", len(df))
    print("Unique stations:", df["GEMS Station Number"].nunique())
    print("Date range:",
          df["Sample Date"].min(),
          "to",
          df["Sample Date"].max())

    print("\nUnits:")
    print(df["Unit"].value_counts().head())

# Compare station and sampling date combinations
print("\n" + "=" * 50)
print("MATCHING STATIONS AND SAMPLE DATES")
print("=" * 50)

for name, df in datasets.items():
    datasets[name] = df.drop_duplicates(
        subset=["GEMS Station Number", "Sample Date"]
    )

common = datasets["Arsenic"][
    ["GEMS Station Number", "Sample Date"]
]

for name in ["pH", "Conductance"]:
    common = common.merge(
        datasets[name][
            ["GEMS Station Number", "Sample Date"]
        ],
        on=["GEMS Station Number", "Sample Date"],
        how="inner"
    )

print("Common station-date combinations:", len(common))

print("\nFirst 20 matching records:")
print(common.head(20).to_string(index=False))

print("\nDATA MATCHING CHECK COMPLETE!")
