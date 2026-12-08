
import pandas as pd

files = {
    "pH": "data/raw/GFQA_v3/pH.csv",
    "Conductance": "data/raw/GFQA_v3/Electrical_Conductance.csv"
}

sample_keys = [
    "GEMS Station Number",
    "Sample Date",
    "Sample Time",
    "Depth",
    "Parameter Code"
]

for name, file_path in files.items():

    print("\n" + "=" * 70)
    print(f"METHOD DIFFERENCE INVESTIGATION: {name}")
    print("=" * 70)

    print("Loading dataset...", flush=True)

    df = pd.read_csv(
        file_path,
        encoding="latin1",
        low_memory=False
    )

    print(f"Loaded {len(df):,} records.", flush=True)

    # Count different reported values and methods
    print("Grouping sample records...", flush=True)

    summary = (
        df.groupby(sample_keys, dropna=False)
        .agg(
            Records=("Value", "size"),
            Different_Values=("Value", "nunique"),
            Different_Methods=("Analysis Method Code", "nunique")
        )
        .reset_index()
    )

    print("Grouping completed.", flush=True)

    # Find groups with multiple methods
    multiple_methods = summary[
        summary["Different_Methods"] > 1
    ]

    # Find groups with different values but only one method
    same_method_differences = summary[
        (summary["Different_Values"] > 1) &
        (summary["Different_Methods"] <= 1)
    ]

    print(
        f"\nGroups with multiple methods: "
        f"{len(multiple_methods):,}"
    )

    print(
        f"Groups with different values but one method: "
        f"{len(same_method_differences):,}"
    )

    # Save investigation files
    summary.to_csv(
        f"{name.lower()}_method_summary.csv",
        index=False
    )

    multiple_methods.to_csv(
        f"{name.lower()}_multiple_methods.csv",
        index=False
    )

    same_method_differences.to_csv(
        f"{name.lower()}_same_method_differences.csv",
        index=False
    )

    print(f"Investigation completed: {name}", flush=True)

print("\nALL INVESTIGATIONS COMPLETED.", flush=True)
