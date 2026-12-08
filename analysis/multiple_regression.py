from pathlib import Path
import pandas as pd
import numpy as np
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor

INPUT = Path("analysis/processed/groundwater_matched_exact.csv")
OUT = Path("analysis/regression")
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT, low_memory=False)

numeric = [
    "As_Value_ug_L",
    "pH_Original Value",
    "EC_Original Value"
]

for col in numeric:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Exclude arsenic records carrying the less-than flag
df = df[df["As_Value Flags"].isna()].copy()

# Require positive arsenic and EC for log transformation
df = df[
    (df["As_Value_ug_L"] > 0) &
    (df["EC_Original Value"] > 0)
].dropna(subset=numeric).copy()


def make_station_data(data):
    station = (
        data.groupby("GEMS Station Number")
        .agg(
            Arsenic=("As_Value_ug_L", "median"),
            pH=("pH_Original Value", "median"),
            EC=("EC_Original Value", "median"),
            Observations=("As_Value_ug_L", "size")
        )
        .reset_index()
    )

    station["log10_As"] = np.log10(station["Arsenic"])
    station["log10_EC"] = np.log10(station["EC"])

    return station.dropna(
        subset=["log10_As", "pH", "log10_EC"]
    )


def run_regression(data, label):
    print("\n" + "=" * 70)
    print(label)
    print("=" * 70)

    print("Number of stations:", len(data))

    X = sm.add_constant(data[["pH", "log10_EC"]])
    y = data["log10_As"]

    model = sm.OLS(y, X).fit(cov_type="HC3")

    print(model.summary())

    print("\nMULTICOLLINEARITY CHECK (VIF)")

    vif_data = pd.DataFrame({
        "Variable": X.columns,
        "VIF": [
            variance_inflation_factor(X.values, i)
            for i in range(X.shape[1])
        ]
    })

    print(vif_data.to_string(index=False))

    return model


# Main analysis
station_all = make_station_data(df)

model_all = run_regression(
    station_all,
    "ALL UNFLAGGED ARSENIC RECORDS"
)

station_all.to_csv(
    OUT / "station_regression_all.csv",
    index=False
)

# Fair-quality sensitivity analysis
fair = df[df["As_Data Quality"].eq("Fair")].copy()
station_fair = make_station_data(fair)

model_fair = run_regression(
    station_fair,
    "FAIR-QUALITY ARSENIC RECORDS ONLY"
)

station_fair.to_csv(
    OUT / "station_regression_fair.csv",
    index=False
)

# Export coefficients
results = []

for label, model in [
    ("All unflagged", model_all),
    ("Fair quality only", model_fair)
]:
    for variable in model.params.index:
        ci = model.conf_int().loc[variable]

        results.append({
            "Dataset": label,
            "Variable": variable,
            "Coefficient": model.params[variable],
            "P_value": model.pvalues[variable],
            "CI_lower": ci.iloc[0],
            "CI_upper": ci.iloc[1],
            "R_squared": model.rsquared,
            "Adjusted_R_squared": model.rsquared_adj,
            "Stations": int(model.nobs)
        })

pd.DataFrame(results).to_csv(
    OUT / "regression_coefficients.csv",
    index=False
)

print("\n" + "=" * 70)
print("REGRESSION ANALYSIS COMPLETE")
print("=" * 70)
print("Results saved in:", OUT)
