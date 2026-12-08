from pathlib import Path
import pandas as pd

file = Path("data/raw/GFQA_v3/GEMStat_station_metadata.csv")

print("=" * 65)
print("TESTING CSV ENCODINGS")
print("=" * 65)

encodings = ["utf-8-sig", "cp1252", "latin1"]

metadata = None
selected_encoding = None

for encoding in encodings:
    try:
        print(f"\nTrying encoding: {encoding}")

        metadata = pd.read_csv(
            file,
            encoding=encoding,
            low_memory=False
        )

        selected_encoding = encoding
        print("SUCCESS!")
        break

    except UnicodeDecodeError as error:
        print("Failed:", error)

if metadata is None:
    raise ValueError("Could not read the CSV using tested encodings.")

print("\nSelected encoding:", selected_encoding)

print("\nDataset dimensions:")
print(metadata.shape)

print("\nAvailable columns:")
for col in metadata.columns:
    print("-", col)

print("\nFirst five records:")
print(metadata.head().to_string())

print("\nMissing values:")
print(metadata.isna().sum().to_string())

print("\nMetadata inspection complete.")
