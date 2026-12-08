import pandas as pd
import os

folder = "data/raw/GFQA_v3"

files = [
    "GEMStat_station_metadata.csv",
    "GEMStat_parameter_metadata.csv",
    "GEMStat_methods_metadata.csv"
]

for filename in files:
    path = os.path.join(folder, filename)

    if os.path.exists(path):
        df = pd.read_csv(path, encoding="latin1", nrows=5)

        print("\n==============================")
        print("FILE:", filename)
        print("==============================")
        print("COLUMNS:")
        print(df.columns.tolist())
        print("\nSAMPLE DATA:")
        print(df.to_string(index=False))

readme = os.path.join(folder, "README_output_format.txt")

if os.path.exists(readme):
    print("\n===== DATASET DOCUMENTATION =====")
    with open(readme, encoding="latin1") as f:
        print(f.read()[:8000])

