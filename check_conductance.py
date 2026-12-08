
import pandas as pd

file_path = "data/raw/GFQA_v3/Electrical_Conductance.csv"

try:
    df = pd.read_csv(file_path, encoding="latin1", nrows=10)

    print("\n===== ELECTRICAL CONDUCTANCE =====")
    print("\nCOLUMNS:")
    print(df.columns.tolist())

    print("\nFIRST 10 ROWS:")
    print(df.to_string(index=False))

except Exception as e:
    print("ERROR:", e)
