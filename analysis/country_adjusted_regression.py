from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

file = Path(
    "analysis/regression/station_regression_with_metadata.csv"
)

output_dir = Path("analysis/regression")
data = pd.read_csv(file)

# Prepare regression variables
data = data.dropna(
    subset=["Arsenic", "pH", "EC", "Country Name"]
).copy()

data = data[
    (data["Arsenic"] > 0) &
    (data["EC"] > 0)
].copy()

data["log10_As"] = np.log10(data["Arsenic"])
data["log10_EC"] = np.log10(data["EC"])

print("=" * 75)
print("COUNTRY-ADJUSTED REGRESSION ANALYSIS")
print("=" * 75)

print("\nTotal stations:", len(data))
print("\nCountry distribution:")
print(data["Country Name"].value_counts().to_string())

# MODEL 1: Original pooled model
model1 = smf.ols(
    "log10_As ~ pH + log10_EC",
    data=data
).fit(cov_type="HC3")

# MODEL 2: Country fixed effects
model2 = smf.ols(
    "log10_As ~ pH + log10_EC + C(Q('Country Name'))",
    data=data
).fit(cov_type="HC3")

print("\n" + "=" * 75)
print("MODEL 1: POOLED REGRESSION")
print("=" * 75)
print(model1.summary())

print("\n" + "=" * 75)
print("MODEL 2: COUNTRY-ADJUSTED REGRESSION")
print("=" * 75)
print(model2.summary())

# Compare main predictor coefficients
comparison = pd.DataFrame({
    "Model": ["Pooled", "Country-adjusted"],
    "pH coefficient": [
        model1.params["pH"],
        model2.params["pH"]
    ],
    "pH p-value": [
        model1.pvalues["pH"],
        model2.pvalues["pH"]
    ],
    "log10_EC coefficient": [
        model1.params["log10_EC"],
        model2.params["log10_EC"]
    ],
    "log10_EC p-value": [
        model1.pvalues["log10_EC"],
        model2.pvalues["log10_EC"]
    ],
    "R-squared": [
        model1.rsquared,
        model2.rsquared
    ]
})

print("\n" + "=" * 75)
print("MODEL COMPARISON")
print("=" * 75)
print(comparison.to_string(index=False))

comparison.to_csv(
    output_dir / "country_regression_comparison.csv",
    index=False
)

# MODEL 3: Interactions for countries with >=30 stations
country_counts = data["Country Name"].value_counts()
eligible = country_counts[country_counts >= 30].index

interaction_data = data[
    data["Country Name"].isin(eligible)
].copy()

interaction_formula = (
    "log10_As ~ pH * C(Q('Country Name'))"
    " + log10_EC * C(Q('Country Name'))"
)

model3 = smf.ols(
    interaction_formula,
    data=interaction_data
).fit(cov_type="HC3")

print("\n" + "=" * 75)
print("MODEL 3: COUNTRY INTERACTION MODEL")
print("=" * 75)
print("Countries included:", list(eligible))
print("Stations:", len(interaction_data))
print(model3.summary())

# Mexico-only regression
mexico = data[data["Country Name"] == "Mexico"].copy()

model_mexico = smf.ols(
    "log10_As ~ pH + log10_EC",
    data=mexico
).fit(cov_type="HC3")

print("\n" + "=" * 75)
print("MEXICO-ONLY REGRESSION")
print("=" * 75)
print(model_mexico.summary())

# Save coefficient tables
for name, model in [
    ("pooled", model1),
    ("country_adjusted", model2),
    ("country_interaction", model3),
    ("mexico_only", model_mexico)
]:
    coefficients = pd.DataFrame({
        "Coefficient": model.params,
        "Std_Error": model.bse,
        "p_value": model.pvalues,
        "CI_Lower": model.conf_int()[0],
        "CI_Upper": model.conf_int()[1]
    })

    coefficients.to_csv(
        output_dir / f"{name}_coefficients.csv"
    )

print("\nRegression outputs saved in:", output_dir)
print("\nCOUNTRY-ADJUSTED ANALYSIS COMPLETE.")
