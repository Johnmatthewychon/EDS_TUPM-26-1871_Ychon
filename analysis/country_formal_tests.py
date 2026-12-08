from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

file = Path("analysis/regression/station_regression_with_metadata.csv")
data = pd.read_csv(file)

data = data.dropna(
    subset=["Arsenic", "pH", "EC", "Country Name"]
).copy()

data = data[
    (data["Arsenic"] > 0) &
    (data["EC"] > 0)
].copy()

data["log10_As"] = np.log10(data["Arsenic"])
data["log10_EC"] = np.log10(data["EC"])

# Country fixed-effects model
model_fe = smf.ols(
    "log10_As ~ pH + log10_EC + C(Q('Country Name'))",
    data=data
).fit(cov_type="HC3")

# Interaction model: countries with at least 30 stations
counts = data["Country Name"].value_counts()
eligible = counts[counts >= 30].index

subset = data[data["Country Name"].isin(eligible)].copy()

model_int = smf.ols(
    "log10_As ~ pH * C(Q('Country Name'))"
    " + log10_EC * C(Q('Country Name'))",
    data=subset
).fit(cov_type="HC3")


def robust_joint_test(model, terms, description):
    if not terms:
        print("\nNo terms found for:", description)
        return

    R = np.zeros((len(terms), len(model.params)))

    for i, term in enumerate(terms):
        R[i, model.params.index.get_loc(term)] = 1

    result = model.wald_test(R, scalar=True)

    print("\n" + "=" * 70)
    print(description)
    print("=" * 70)
    print("Terms tested:", len(terms))
    print("Wald statistic:", float(result.statistic))
    print("Degrees of freedom:", result.df_denom)
    print("p-value:", float(result.pvalue))


# 1. Joint test of country fixed effects
country_terms = [
    name for name in model_fe.params.index
    if name.startswith("C(Q('Country Name'))[T.")
]

robust_joint_test(
    model_fe,
    country_terms,
    "JOINT TEST: COUNTRY FIXED EFFECTS"
)

# 2. Joint test of pH interactions
ph_terms = [
    name for name in model_int.params.index
    if name.startswith("pH:C(")
]

robust_joint_test(
    model_int,
    ph_terms,
    "JOINT TEST: COUNTRY DIFFERENCES IN pH ASSOCIATION"
)

# 3. Joint test of EC interactions
ec_terms = [
    name for name in model_int.params.index
    if name.startswith("log10_EC:C(")
]

robust_joint_test(
    model_int,
    ec_terms,
    "JOINT TEST: COUNTRY DIFFERENCES IN EC ASSOCIATION"
)

# Save model information
results = pd.DataFrame({
    "Model": ["Country fixed effects", "Country interactions"],
    "Observations": [int(model_fe.nobs), int(model_int.nobs)],
    "R_squared": [model_fe.rsquared, model_int.rsquared],
    "Adjusted_R_squared": [
        model_fe.rsquared_adj,
        model_int.rsquared_adj
    ]
})

results.to_csv(
    "analysis/regression/country_model_fit_summary.csv",
    index=False
)

print("\nModel fit summary:")
print(results.to_string(index=False))

print("\nFormal country tests complete.")
