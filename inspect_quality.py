import pandas as pd
import os

folder = "data/raw/GFQA_v3"

files = [
    "Arsenic.csv", "Cadmium.csv", "Chromium.csv",
    "Copper.csv", "Iron.csv", "Lead.csv",
    "Manganese.csv", "Mercury.csv", "Nickel.csv",
    "Zinc.csv", "pH.csv", "Electrical_Conductance.csv"
]

for filename in files:
    path = os.path.join(folder, filename)

    if not os.path.exists(path):
        continue

    df = pd.read_csv(path, encoding="latin1", low_memory=False)

    print("\n" + "=" * 60)
    print("FILE:", filename)
    print("=" * 60)

    for column in ["Unit", "Value Flags", "Data Quality", "Parameter Code"]:
        if column in df.columns:
            print(f"\n{column} — most common values:")
            print(df[column].value_counts(dropna=False).head(10).to_string())

    print("\nSample records:")
    columns = [
        "GEMS Station Number", "Sample Date",
        "Parameter Code", "Value", "Unit",
        "Value Flags", "Data Quality"
    ]
    available = [c for c in columns if c in df.columns]
    print(df[available].head(3).to_string(index=False))

