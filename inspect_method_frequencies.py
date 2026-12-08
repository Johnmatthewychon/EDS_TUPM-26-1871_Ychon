
import pandas as pd

files = {
    "pH": "data/raw/GFQA_v3/pH.csv",
    "Conductance": "data/raw/GFQA_v3/Electrical_Conductance.csv"
}

for name, file_path in files.items():

    print("\n" + "=" * 65)
    print(f"METHOD FREQUENCIES: {name}")
    print("=" * 65)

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
        .value_counts()
    )

    print("\nAnalysis Method Code frequencies:")
    print(methods.head(20).to_string())

    print("\nNumber of distinct method codes:")
    print(df["Analysis Method Code"].nunique(dropna=False))

    output_file = f"{name.lower()}_method_frequencies.csv"

    methods.to_csv(output_file, header=["Record Count"])

    print(f"\nSaved: {output_file}")

print("\nMETHOD FREQUENCY INVESTIGATION COMPLETED.")
