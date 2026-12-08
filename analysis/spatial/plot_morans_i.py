import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Load results
input_file = Path("analysis/spatial/morans_i_results.csv")
output_file = Path("analysis/spatial/morans_i_country_comparison.png")

df = pd.read_csv(input_file)

# Exclude pooled result; compare individual countries only
df = df[df["Area"] != "All countries pooled"].copy()
df = df.sort_values("Morans_I")

# Significance categories
def classify(p):
    if p < 0.05:
        return "Significant"
    elif p == 0.05:
        return "Borderline"
    return "Not significant"

df["Significance"] = df["Permutation_p"].apply(classify)

colors = {
    "Significant": "#2878B5",
    "Borderline": "#E69F00",
    "Not significant": "#999999"
}

fig, ax = plt.subplots(figsize=(10, 6))

bars = ax.barh(
    df["Area"],
    df["Morans_I"],
    color=[colors[x] for x in df["Significance"]]
)

ax.axvline(0, color="black", linewidth=0.8)
ax.set_xlabel("Global Moran's I")
ax.set_ylabel("Country")
ax.set_title(
    "Country-Level Spatial Autocorrelation of Groundwater Arsenic",
    fontsize=13,
    fontweight="bold"
)

# Add Moran's I and p-value labels
for bar, (_, row) in zip(bars, df.iterrows()):
    x = bar.get_width()
    ax.text(
        x + 0.008,
        bar.get_y() + bar.get_height() / 2,
        f'I = {row["Morans_I"]:.3f}, p = {row["Permutation_p"]:.3f}',
        va="center",
        fontsize=8
    )

from matplotlib.patches import Patch

legend_items = [
    Patch(facecolor=colors["Significant"], label="Significant (p < .05)"),
    Patch(facecolor=colors["Borderline"], label="Borderline (p = .05)"),
    Patch(facecolor=colors["Not significant"], label="Not significant")
]

ax.legend(handles=legend_items, loc="lower right", fontsize=8)
ax.grid(axis="x", linestyle="--", alpha=0.3)
ax.set_axisbelow(True)

plt.tight_layout()
output_file.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(output_file, dpi=300, bbox_inches="tight")
plt.close()

print("FIGURE GENERATED SUCCESSFULLY")
print(f"Saved to: {output_file}")
print(f"Countries plotted: {len(df)}")
