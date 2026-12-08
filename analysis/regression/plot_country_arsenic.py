import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

input_file = Path("analysis/regression/country_arsenic_summary.csv")
output_file = Path("analysis/regression/country_arsenic_comparison.png")

df = pd.read_csv(input_file)
df = df.dropna(subset=["Median_As", "Q1_As", "Q3_As"])
df = df[(df["Median_As"] > 0) & (df["Q1_As"] > 0) & (df["Q3_As"] > 0)]

df = df.sort_values("Median_As").reset_index(drop=True)

fig, ax = plt.subplots(figsize=(10, 7))

xerr = [
    df["Median_As"] - df["Q1_As"],
    df["Q3_As"] - df["Median_As"]
]

ax.errorbar(
    df["Median_As"],
    range(len(df)),
    xerr=xerr,
    fmt="o",
    markersize=6,
    capsize=4,
    elinewidth=1.5
)

labels = [
    f'{row["Country Name"]} (n={int(row["Stations"])})'
    for _, row in df.iterrows()
]

ax.set_yticks(range(len(df)))
ax.set_yticklabels(labels)
ax.set_xscale("log")
ax.set_xlabel("Groundwater arsenic concentration (dataset units)")
ax.set_ylabel("Country")
ax.set_title(
    "Groundwater Arsenic Concentrations Across Countries",
    fontsize=13,
    fontweight="bold"
)

ax.grid(axis="x", linestyle="--", alpha=0.3)
ax.set_axisbelow(True)

plt.tight_layout()
output_file.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(output_file, dpi=300, bbox_inches="tight")
plt.close()

print("FIGURE GENERATED SUCCESSFULLY")
print(f"Saved to: {output_file}")
print(f"Countries plotted: {len(df)}")
print("Displayed: median and interquartile range (Q1-Q3)")
