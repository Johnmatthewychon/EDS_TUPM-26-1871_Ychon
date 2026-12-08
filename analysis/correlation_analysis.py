import pandas as pd
from scipy.stats import spearmanr

file = "analysis/processed/groundwater_matched_exact.csv"
df = pd.read_csv(file, low_memory=False)

# Select arsenic records without the "<" reporting flag
candidate = df[df["As_Value Flags"].isna()].copy()

# Convert variables to numeric
columns = [
    "As_Value_ug_L",
    "pH_Original Value",
    "EC_Original Value"
]

for col in columns:
    candidate[col] = pd.to_numeric(candidate[col], errors="coerce")

def correlation_analysis(data, label):
    print("\n" + "=" * 65)
    print(label)
    print("=" * 65)

    comparisons = [
        ("Arsenic vs pH", "pH_Original Value"),
        ("Arsenic vs Conductivity", "EC_Original Value")
    ]

    for title, variable in comparisons:
        pair = data[["As_Value_ug_L", variable]].dropna()

        result = spearmanr(
            pair["As_Value_ug_L"],
            pair[variable]
        )

        print("\n", title)
        print("Observations:", len(pair))
        print("Spearman rho:", round(result.statistic, 4))
        print("P-value:", f"{result.pvalue:.6g}")

# Main analysis
correlation_analysis(
    candidate,
    "ALL UNFLAGGED ARSENIC RECORDS"
)

# Sensitivity analysis: Fair-quality arsenic records
fair = candidate[
    candidate["As_Data Quality"].eq("Fair")
].copy()

correlation_analysis(
    fair,
    "FAIR-QUALITY ARSENIC RECORDS ONLY"
)

print("\nUnique stations:",
      candidate["GEMS Station Number"].nunique())

print("\nAnalysis complete.")
