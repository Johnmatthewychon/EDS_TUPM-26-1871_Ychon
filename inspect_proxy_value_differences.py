print("SCRIPT STARTED SUCCESSFULLY")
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
    print(f"VALUE DIFFERENCE INVESTIGATION: {name}")
    print("=" * 70)

    df = pd.read_csv(
        file_path,
        encoding="latin1",
        low_memory=False
    )

    df["Numeric Value"] = pd.to_numeric(
        df["Value"],
        errors="coerce"
    )

    # Find sample groups with different reported values
    grouped = df.groupby(
        sample_keys,
        dropna=False
    )["Value"].nunique(dropna=False)

    different_groups = grouped[grouped > 1].index

    # Retrieve all original records belonging to those groups
    if len(different_groups) > 0:

        different_records = df.set_index(
            sample_keys
        ).loc[different_groups].reset_index()

        # Display relevant source information
        columns_to_show = [
            "GEMS Station Number",
            "Sample Date",
            "Sample Time",
            "Depth",
            "Parameter Code",
            "Analysis Method Code",
            "Value Flags",
            "Value",
            "Unit",
            "Data Quality"
        ]

        print(
            f"\nGroups with different values: "
            f"{len(different_groups):,}"
        )

        print(
            "\nFirst 30 records with different values:\n"
        )

        print(
            different_records[columns_to_show]
            .head(30)
            .to_string(index=False)
        )

        output_file = (
            f"{name.lower()}_value_differences.csv"
        )

        different_records.to_csv(
            output_file,
            index=False
        )

        print(f"\nSaved: {output_file}")

    else:
        print("\nNo differing-value groups found.")

print("\nINVESTIGATION COMPLETED.")
