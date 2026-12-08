from pathlib import Path
import pandas as pd

BASE = Path("analysis/processed")
OUT = Path("analysis/processed")

def load_file(name):
    df = pd.read_csv(BASE / name, low_memory=False)

    df["Sample Date"] = df["Sample Date"].astype("string").str.strip()
    df["Sample Time"] = df["Sample Time"].astype("string").str.strip()

    df["Depth"] = pd.to_numeric(df["Depth"], errors="coerce")

    return df

# Load processed groundwater datasets
arsenic = load_file("groundwater_arsenic.csv")
ph = load_file("groundwater_ph.csv")
ec = load_file("groundwater_conductivity.csv")

# Apply quality filters
ph = ph[
    ~ph["Data Quality"].isin(["Pending review", "Suspect"])
].copy()

ec = ec[
    ~ec["Data Quality"].isin(["Pending review", "Suspect"])
].copy()

# Remove physically invalid pH values
ph_values = pd.to_numeric(ph["Original Value"], errors="coerce")
ph = ph[ph_values.between(0, 14)].copy()

# Retain arsenic records, including censored records
arsenic["Value_ug_L"] = pd.to_numeric(
    arsenic["Value_ug_L"], errors="coerce"
)

# Matching keys
keys = [
    "GEMS Station Number",
    "Sample Date",
    "Sample Time",
    "Depth"
]

# Keep all source information with distinct prefixes
def prepare(df, prefix):
    selected = df[keys + [
        "Original Value",
        "Value Flags",
        "Data Quality",
        "Analysis Method Code"
    ]].copy()

    return selected.rename(columns={
        column: f"{prefix}_{column}"
        for column in selected.columns
        if column not in keys
    })

a = prepare(arsenic, "As")
a["As_Value_ug_L"] = arsenic["Value_ug_L"].values

p = prepare(ph, "pH")
c = prepare(ec, "EC")

# Count duplicate keys before matching
print("DUPLICATE MATCHING KEYS")
for label, df in [("As", a), ("pH", p), ("EC", c)]:
    print(label, "rows:", len(df))
    print(label, "duplicate keys:", df.duplicated(keys, keep=False).sum())

# Only exact keys that occur once in each dataset are eligible
a_unique = a[~a.duplicated(keys, keep=False)]
p_unique = p[~p.duplicated(keys, keep=False)]
c_unique = c[~c.duplicated(keys, keep=False)]

matched = a_unique.merge(
    p_unique, on=keys, how="inner", validate="one_to_one"
)

matched = matched.merge(
    c_unique, on=keys, how="inner", validate="one_to_one"
)

output = OUT / "groundwater_matched_exact.csv"
matched.to_csv(output, index=False)

print("\nMATCHING RESULTS")
print("Unique arsenic keys:", len(a_unique))
print("Unique pH keys:", len(p_unique))
print("Unique EC keys:", len(c_unique))
print("Exact three-variable matches:", len(matched))
print("Matched stations:", matched["GEMS Station Number"].nunique())
print("Output:", output)

print("\nNOTE:")
print("Repeated keys were excluded from this initial exact-match file,")
print("not averaged. Original source files remain unchanged.")
