import pandas as pd
import os

folder = "data/raw/GFQA_v3"

files = [
    "Arsenic.csv", "Cadmium.csv", "Chromium.csv",
    "Copper.csv", "Iron.csv", "Lead.csv",
    "Manganese.csv", "Mercury.csv", "Nickel.csv",
    "Zinc.csv", "pH.csv", "Electrical_Conductance.csv"
]

print("\n===== DATASET OVERVIEW =====")

for filename in files:
    path = os.path.join(folder, filename)

    if os.path.exists(path):
        df = pd.read_csv(path, encoding="latin1")

        print(f"\n{filename}")
        print("Rows:", len(df))
        print("Stations:", df["GEMS Station Number"].nunique())
        print("Date range:",
              df["Sample Date"].min(), "to",
              df["Sample Date"].max())
        print("Missing values:", df["Value"].isna().sum())
        print("Units:", df["Unit"].dropna().unique()[:5])

