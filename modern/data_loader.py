"""
Loads the Salesfact Excel workbook and computes all dashboard metrics.
Results are cached at module load time — the file is ~100 MB so we read once.
"""
import pandas as pd
import numpy as np
from pathlib import Path
import warnings

warnings.filterwarnings("ignore", category=UserWarning)

DATA_FILE = Path(__file__).parent.parent / "data" / "salesfact.xlsx"

_cache: dict = {}


def _load() -> dict:
    if _cache:
        return _cache

    xl = pd.ExcelFile(DATA_FILE, engine="openpyxl")

    sf = xl.parse("Salesfact", parse_dates=["Date"])
    prod = xl.parse("Product")
    date_dim = xl.parse("Date", parse_dates=["Date"])
    geo = xl.parse("Geo")
    mfr = xl.parse("Manufacturer")
    sentiment = xl.parse("Sentiment")

    # Normalise column names
    sf.columns = sf.columns.str.strip()
    prod.columns = prod.columns.str.strip()
    date_dim.columns = date_dim.columns.str.strip()
    geo.columns = geo.columns.str.strip()
    mfr.columns = mfr.columns.str.strip()
    sentiment.columns = sentiment.columns.str.strip()

    # Join fact → product
    df = sf.merge(prod[["ProductID", "Manufacturer", "Category", "Segment", "isNike"]], on="ProductID", how="left")

    # Join fact → date dimension
    df = df.merge(
        date_dim[["Date", "Year", "MonthNo", "Quarter", "Rolling Period", "Month"]].drop_duplicates("Date"),
        on="Date", how="left"
    )

    # Join fact → geo
    df = df.merge(geo[["Zip", "State", "Region", "District"]], on="Zip", how="left")

    df["is_nike"] = df["isNike"].str.strip().str.lower() == "yes"
    df["Year"] = df["Year"].fillna(df["Date"].dt.year).astype("Int64")
    df["MonthNo"] = df["MonthNo"].fillna(df["Date"].dt.month).astype("Int64")
    df["YearMonth"] = df["Date"].dt.to_period("M")
    df["Revenue"] = pd.to_numeric(df["Revenue"], errors="coerce")

    _cache.update({
        "df": df,
        "mfr": mfr,
        "sentiment": sentiment,
        "prod": prod,
        "geo": geo,
    })
    return _cache


# ── Page 1: Market Share ─────────────────────────────────────────────────────

def market_share_over_time() -> pd.DataFrame:
    df = _load()["df"]
    monthly = df.groupby("YearMonth").agg(
        total_units=("Units", "sum"),
        nike_units=("Units", lambda x: x[df.loc[x.index, "is_nike"]].sum())
    ).reset_index()
    monthly["ms_pct"] = monthly["nike_units"] / monthly["total_units"] * 100
    monthly["ms_rolling12"] = monthly["ms_pct"].rolling(12, min_periods=1).mean()
    monthly["YearMonth"] = monthly["YearMonth"].dt.to_timestamp()
    return monthly.sort_values("YearMonth")


def units_by_month_manufacturer(top_n: int = 6) -> pd.DataFrame:
    df = _load()["df"]
    top_mfrs = df.groupby("Manufacturer")["Units"].sum().nlargest(top_n).index.tolist()
    sub = df[df["Manufacturer"].isin(top_mfrs)]
    out = sub.groupby(["YearMonth", "Manufacturer"])["Units"].sum().reset_index()
    out["YearMonth"] = out["YearMonth"].dt.to_timestamp()
    return out.sort_values("YearMonth")


def category_volume_by_segment() -> pd.DataFrame:
    df = _load()["df"]
    return (df.groupby("Segment")["Units"].sum()
              .reset_index()
              .sort_values("Units", ascending=False))


def market_share_yoy_change() -> pd.DataFrame:
    df = _load()["df"].dropna(subset=["Rolling Period"])
    yearly = df.groupby(["Year", "Rolling Period"]).agg(
        total=("Units", "sum"),
        nike=("Units", lambda x: x[df.loc[x.index, "is_nike"]].sum())
    ).reset_index()
    yearly["ms"] = yearly["nike"] / yearly["total"] * 100
    pivot = yearly.pivot_table(index="Rolling Period", columns="Year", values="ms")
    cols = sorted(pivot.columns)
    if len(cols) >= 2:
        pivot["yoy_change"] = pivot[cols[-1]] - pivot[cols[-2]]
    else:
        pivot["yoy_change"] = 0
    return pivot[["yoy_change"]].reset_index()


# ── Page 2: YTD Category ─────────────────────────────────────────────────────

def ytd_units_by_manufacturer_region(year: int | None = None) -> pd.DataFrame:
    df = _load()["df"]
    if year is None:
        year = int(df["Year"].dropna().max())
    sub = df[df["Year"] == year]
    return (sub.groupby(["Manufacturer", "Region"])["Units"]
               .sum()
               .reset_index()
               .dropna())


def units_by_month_all_manufacturers(top_n: int = 6) -> pd.DataFrame:
    df = _load()["df"]
    top_mfrs = df.groupby("Manufacturer")["Units"].sum().nlargest(top_n).index.tolist()
    sub = df[df["Manufacturer"].isin(top_mfrs)]
    out = sub.groupby(["YearMonth", "Manufacturer"])["Units"].sum().reset_index()
    out["YearMonth"] = out["YearMonth"].dt.to_timestamp()
    return out.sort_values("YearMonth")


# ── Page 3: Growth Opportunities ─────────────────────────────────────────────

def category_segment_breakdown() -> pd.DataFrame:
    df = _load()["df"]
    return df.groupby("Segment")["Units"].sum().reset_index()


def top4_revenue_by_year() -> pd.DataFrame:
    df = _load()["df"]
    top4 = df.groupby("Manufacturer")["Revenue"].sum().nlargest(4).index.tolist()
    sub = df[df["Manufacturer"].isin(top4)].dropna(subset=["Revenue"])
    return (sub.groupby(["Year", "Manufacturer"])["Revenue"]
               .sum()
               .reset_index()
               .dropna())


def top4_units_by_year() -> pd.DataFrame:
    df = _load()["df"]
    top4 = df.groupby("Manufacturer")["Units"].sum().nlargest(4).index.tolist()
    sub = df[df["Manufacturer"].isin(top4)]
    return (sub.groupby(["Year", "Manufacturer"])["Units"]
               .sum()
               .reset_index()
               .dropna())


def available_years() -> list[int]:
    df = _load()["df"]
    return sorted(df["Year"].dropna().unique().astype(int).tolist())
