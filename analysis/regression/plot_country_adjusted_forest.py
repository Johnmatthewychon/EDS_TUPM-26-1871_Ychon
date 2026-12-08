import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

folder = Path("analysis/regression")
input_file = folder / "country_adjusted_coefficients.csv"
output_file = folder / "country_adjusted_forest_plot.png"

df = pd.read_csv(input_file)

# Remove the intercept; retain predictors and country effects
df = df[df["Unnamed: 0"] != "Intercept"].copy()

def make_label(term):
    if term == "pH":
        return "pH"
    if term == "log10_EC":
        return "log10(EC)"
    country = term.split("[T.")[-1].replace("]", "")
    return f"{country} vs Belgium"

df["Label"] = df["Unnamed: 0"].apply(make_label)
df = df.sort_values("Coefficient").reset_index(drop=True)

# Asymmetric 95% confidence interval distances
lower_error = df["Coefficient"] - df["CI_Lower"]
upper_error = df["CI_Upper"] - df["Coefficient"]

fig, ax = plt.subplots(figsize=(10, 8))

ax.errorbar(
    df["Coefficient"],
    range(len(df)),
    xerr=[lower_error, upper_error],
    fmt="o",
    markersize=5,
    capsize=3,
    elinewidth=1.3
)

ax.axvline(0, color="black", linestyle="--", linewidth=1)

ax.set_yticks(range(len(df)))
ax.set_yticklabels(df["Label"])
ax.set_xlabel("Regression coefficient (95% confidence interval)")
ax.set_ylabel("Predictor / country comparison")
ax.set_title(
    "Country-Adjusted Regression Coefficients for Groundwater Arsenic",
    fontsize=13,
    fontweight="bold"
)

ax.grid(axis="x", linestyle=":", alpha=0.35)
ax.set_axisbelow(True)

plt.tight_layout()
plt.savefig(output_file, dpi=300, bbox_inches="tight")
plt.close()

print("FIGURE GENERATED SUCCESSFULLY")
print(f"Saved to: {output_file}")
print(f"Coefficients plotted: {len(df)}")
print("Model: log10(arsenic) ~ pH + log10(EC) + country")
print("Reference country: Belgium")
