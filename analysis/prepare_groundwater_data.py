from pathlib import Path
import pandas as pd

BASE = Path("data/raw/GFQA_v3")
OUT = Path("analysis/processed")
OUT.mkdir(parents=True, exist_ok=True)

# 1. Identify groundwater stations
metadata = pd.read_csv(
    BASE / "GEMStat_station_metadata.csv",
    encoding="latin1",
    usecols=["GEMS Station Number", "Water Type"],
    low_memory=False
)

groundwater_ids = set(
    metadata.loc[
        metadata["Water Type"].eq("Groundwater station"),
        "GEMS Station Number"
    ].dropna()
)

# 2. Define source datasets and parameters
datasets = {
    "arsenic": ("Arsenic.csv", "As-Tot"),
    "ph": ("pH.csv", "pH"),
    "conductivity": ("Electrical_Conductance.csv", "EC")
}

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
    "Data Quality",
    "Integrated Value",
    "Remark"
]

# 3. Filter and preserve original observations
for name, (filename, parameter) in datasets.items():
    print(f"\nProcessing {name}...")

    df = pd.read_csv(
        BASE / filename,
        encoding="latin1",
        usecols=columns,
        low_memory=False
    )

    df = df[
        df["Parameter Code"].eq(parameter)
        & df["GEMS Station Number"].isin(groundwater_ids)
    ].copy()

    df["Original Value"] = pd.to_numeric(
        df["Value"], errors="coerce"
    )

    # Keep original units and values; add a standardized field.
    if name == "arsenic":
        df["Value_ug_L"] = pd.NA
        valid_unit = df["Unit"].eq("mg/l")
        df.loc[valid_unit, "Value_ug_L"] = (
            df.loc[valid_unit, "Original Value"] * 1000
        )
        df["Standardized Unit"] = "µg/L"

    elif name == "conductivity":
        df["Value_standardized"] = df["Original Value"]
        df["Standardized Unit"] = "µS/cm"

    else:
        df["Value_standardized"] = df["Original Value"]
        df["Standardized Unit"] = "pH"

    output = OUT / f"groundwater_{name}.csv"
    df.to_csv(output, index=False)

    print("Records saved:", len(df))
    print("Stations:", df["GEMS Station Number"].nunique())
    print("Output:", output)

print("\nProcessing complete.")
print("Original observations and repeated records were preserved.")
