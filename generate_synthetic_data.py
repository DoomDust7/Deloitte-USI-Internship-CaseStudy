"""
Generates a synthetic salesfact.xlsx that mirrors the schema and statistical
profile of the real dataset without exposing proprietary business data.
Run once: python generate_synthetic_data.py
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)

OUT = Path(__file__).parent / "data" / "salesfact.xlsx"

# ── Constants ────────────────────────────────────────────────────────────────

MANUFACTURERS = [
    (1,  "Puma",           False),
    (2,  "ALDO",           False),
    (3,  "Coach",          False),
    (4,  "Saucony",        False),
    (5,  "New Balance",    False),
    (6,  "Converse",       False),
    (7,  "Nike",           True),
    (8,  "Dune London",    False),
    (9,  "Steve Madden",   False),
    (10, "Vans",           False),
    (11, "Timberland",     False),
    (12, "Adidas",         False),
    (13, "Reebok",         False),
    (14, "Armani Exchange",False),
]

CATEGORIES  = ["Urban", "Mix", "Rural", "Youth"]
SEGMENTS    = ["Convenience", "Extreme", "Moderation", "Regular",
               "All Season", "Select", "Youth", "Productivity"]

STATES = [
    "AL","AK","AZ","AR","CA","CO","CT","DE","FL","GA","HI","ID","IL","IN","IA",
    "KS","KY","LA","ME","MD","MA","MI","MN","MS","MO","MT","NE","NV","NH","NJ",
    "NM","NY","NC","ND","OH","OK","OR","PA","RI","SC","SD","TN","TX","UT","VT",
    "VA","WA","WV","WI","WY",
]
REGIONS   = ["East","Central","West"]
DISTRICTS = [f"District #{i}" for i in range(1, 40)]

N_PRODUCTS  = 2_412
N_SALES     = 200_000   # synthetic volume (real has ~1M, but 200k keeps file manageable)
N_GEO       = 8_000
N_SENTIMENT = 5_000

# ── 1. Manufacturer ──────────────────────────────────────────────────────────

mfr_df = pd.DataFrame(MANUFACTURERS, columns=["ManufacturerID", "Manufacturer", "MfgisNike"])

# ── 2. Product ───────────────────────────────────────────────────────────────

mfr_ids   = [m[0] for m in MANUFACTURERS]
mfr_names = [m[1] for m in MANUFACTURERS]

prod_mfr_idx = rng.integers(0, len(MANUFACTURERS), size=N_PRODUCTS)
product_df = pd.DataFrame({
    "ProductID":      np.arange(1, N_PRODUCTS + 1),
    "ManufacturerID": [mfr_ids[i]   for i in prod_mfr_idx],
    "Manufacturer":   [mfr_names[i] for i in prod_mfr_idx],
    "Category":       rng.choice(CATEGORIES, size=N_PRODUCTS),
    "Segment":        rng.choice(SEGMENTS,   size=N_PRODUCTS),
    "Product":        [f"Product-{i:04d}" for i in range(1, N_PRODUCTS + 1)],
    "isNike":         ["Yes" if mfr_names[i] == "Nike" else "No" for i in prod_mfr_idx],
    "IsCompete":      rng.choice(["Yes", "No"], size=N_PRODUCTS, p=[0.4, 0.6]),
    "IsCompeteHide":  rng.choice(["Y", "N"],    size=N_PRODUCTS, p=[0.3, 0.7]),
})

# ── 3. Date dimension (2005-01-01 → 2015-12-31) ───────────────────────────

all_dates = pd.date_range("2005-01-01", "2015-12-31", freq="D")
months_since_start = ((all_dates.year - 2005) * 12 + all_dates.month).values
month_index = pd.Series(all_dates).dt.to_period("M").rank(method="dense").values.astype(int)

rolling_periods = [
    "Running 12 Months", "Running 13-24 Months", "Running 25-36 Months",
    "Running 37-48 Months", "Running 49-60 Months", "Running 61-72 Months",
]

def rolling_label(mi):
    bucket = (mi - 1) // 12
    return rolling_periods[min(bucket, len(rolling_periods) - 1)]

date_df = pd.DataFrame({
    "Date":           all_dates,
    "Year":           all_dates.year,
    "Month":          [d.strftime("%b-%y") for d in all_dates],
    "Quarter":        ["Q" + str((d.month - 1) // 3 + 1) for d in all_dates],
    "MonthNo":        all_dates.month,
    "MonthIndex":     month_index,
    "Running Months": months_since_start,
    "Rolling Period": [rolling_label(mi) for mi in month_index],
    "Running Year":   ((months_since_start - 1) // 12) + 1,
})

# ── 4. Geo ───────────────────────────────────────────────────────────────────

zips  = rng.choice(range(1001, 99951), size=N_GEO, replace=False)
state_for_zip  = rng.choice(STATES,    size=N_GEO)
region_for_zip = rng.choice(REGIONS,   size=N_GEO)
dist_for_zip   = rng.choice(DISTRICTS, size=N_GEO)

geo_df = pd.DataFrame({
    "Zip":      zips,
    "City":     [f"City-{z}" for z in zips],
    "State":    state_for_zip,
    "Region":   region_for_zip,
    "District": dist_for_zip,
})

# ── 5. Salesfact ─────────────────────────────────────────────────────────────

sale_dates   = rng.choice(all_dates, size=N_SALES)
sale_prodids = rng.integers(1, N_PRODUCTS + 1, size=N_SALES)
sale_zips    = rng.choice(zips, size=N_SALES)

# Revenue: log-normal to mimic realistic price spread ($400–$40k)
revenue = np.round(np.exp(rng.normal(8.5, 0.7, size=N_SALES)).clip(400, 41000), 2)
# Inject ~40 missing revenue values
missing_idx = rng.choice(N_SALES, size=40, replace=False)
revenue = revenue.astype(object)
revenue[missing_idx] = np.nan

salesfact_df = pd.DataFrame({
    "ProductID": sale_prodids,
    "Date":      sale_dates,
    "Zip":       sale_zips,
    "Units":     np.ones(N_SALES, dtype=int),
    "Revenue":   revenue,
})

# ── 6. Sentiment ─────────────────────────────────────────────────────────────

sent_dates = rng.choice(pd.date_range("2013-01-01", "2014-12-31"), size=N_SENTIMENT)
sent_df = pd.DataFrame({
    "DateID":        rng.integers(7, 25, size=N_SENTIMENT),
    "StateID":       rng.integers(1, 50, size=N_SENTIMENT),
    "ManufacturerID":rng.choice(mfr_ids, size=N_SENTIMENT),
    "Score":         rng.integers(10, 91, size=N_SENTIMENT),
    "Date":          sent_dates,
    "State":         rng.choice(STATES, size=N_SENTIMENT),
    "Zip":           rng.choice(zips,   size=N_SENTIMENT),
    "ProductID":     rng.integers(1, N_PRODUCTS + 1, size=N_SENTIMENT),
})

# ── Write Excel ───────────────────────────────────────────────────────────────

print(f"Writing {OUT} ...")
with pd.ExcelWriter(OUT, engine="openpyxl") as writer:
    salesfact_df.to_excel(writer, sheet_name="Salesfact",    index=False)
    product_df.to_excel(  writer, sheet_name="Product",       index=False)
    sent_df.to_excel(     writer, sheet_name="Sentiment",     index=False)
    mfr_df.to_excel(      writer, sheet_name="Manufacturer",  index=False)
    date_df.to_excel(     writer, sheet_name="Date",          index=False)
    geo_df.to_excel(      writer, sheet_name="Geo",           index=False)

import os
size_mb = os.path.getsize(OUT) / 1e6
print(f"Done — {size_mb:.1f} MB  ({N_SALES:,} sales rows)")
