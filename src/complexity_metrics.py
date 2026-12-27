"""Balassa RCA, count-based HHI, and HS4 co-occurrence.

RCA modes:
  sample: denominator is the country-product panel you pass (18-country Case 01).
  world:  denominator uses data/external_benchmarks world HS6 totals when present.

Do not mix HS4 teaching rows with HS6 case rows in one denominator.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Iterable

import pandas as pd


EXTERNAL_DIR = Path(__file__).resolve().parents[1] / "data" / "external_benchmarks"


def balassa_rca(
    country_product: pd.DataFrame,
    country_totals: pd.DataFrame,
    *,
    country_col: str = "country",
    product_col: str = "hs4",
    value_col: str = "export_usd",
    total_col: str = "export_usd",
    world_product_totals: pd.DataFrame | None = None,
    world_total: float | None = None,
    mode: str = "sample",
) -> pd.DataFrame:
    """Return one RCA row per country-product.

    mode='sample' uses panel sums as the world.
    mode='world' requires world_product_totals and world_total, or a loaded
    external CSV. Raises FileNotFoundError if world mode has no file and no
    explicit totals.
    """
    cp = country_product[[country_col, product_col, value_col]].copy()
    tot = country_totals[[country_col, total_col]].copy()
    cp[value_col] = pd.to_numeric(cp[value_col], errors="raise")
    tot[total_col] = pd.to_numeric(tot[total_col], errors="raise")
    tot = tot.rename(columns={total_col: "country_export_usd"})

    if mode == "world":
        product_world, grand_total, label = _world_denominator(
            cp, product_col, value_col, world_product_totals, world_total
        )
    elif mode == "sample":
        product_world = cp.groupby(product_col, as_index=True)[value_col].sum()
        grand_total = float(tot["country_export_usd"].sum())
        label = "18-country sample"
    else:
        raise ValueError("mode must be 'sample' or 'world'")

    if grand_total <= 0:
        raise ValueError("world total must be positive")

    merged = cp.merge(tot, on=country_col, how="left")
    if merged["country_export_usd"].isna().any():
        missing = merged.loc[merged["country_export_usd"].isna(), country_col].unique()
        raise ValueError(f"missing country totals: {list(missing)}")

    prod_world = merged[product_col].map(product_world).astype(float)
    share_c = merged[value_col] / merged["country_export_usd"]
    share_w = prod_world / grand_total
    rca = share_c / share_w.replace(0, pd.NA)

    out = merged[[country_col, product_col]].copy()
    out["export_usd"] = merged[value_col].astype(float)
    out["country_export_usd"] = merged["country_export_usd"].astype(float)
    out["product_world_usd"] = prod_world
    out["world_total_usd"] = grand_total
    out["rca"] = rca.astype(float)
    out["rca_mode"] = label
    return out


def _world_denominator(
    cp: pd.DataFrame,
    product_col: str,
    value_col: str,
    world_product_totals: pd.DataFrame | None,
    world_total: float | None,
) -> tuple[pd.Series, float, str]:
    if world_product_totals is not None and world_total is not None:
        series = world_product_totals.set_index(product_col)[value_col]
        return series, float(world_total), "external world"
    path = EXTERNAL_DIR / "world_hs6_exports_2024.csv"
    if not path.exists():
        raise FileNotFoundError(
            "world RCA needs data/external_benchmarks/world_hs6_exports_2024.csv "
            "or explicit world totals. Do not invent a world total."
        )
    ext = pd.read_csv(path)
    if "hs4" not in ext.columns and "hs6" in ext.columns:
        ext = ext.copy()
        ext["hs4"] = ext["hs6"].astype(str).str[:4]
        ext = ext.groupby("hs4", as_index=False)["export_usd"].sum()
    series = ext.set_index("hs4")["export_usd"]
    return series, float(ext["export_usd"].sum()), "external world"


def count_hhi(counts: Iterable[float]) -> float:
    """Herfindahl index on counts. Empty list is 0. Shares sum to 1 over positive counts only."""
    values = [float(x) for x in counts if float(x) > 0]
    total = sum(values)
    if total <= 0:
        return 0.0
    return sum((v / total) ** 2 for v in values)


def node_concentration(occupancy: pd.DataFrame, count_col: str = "distinct_orgs") -> dict:
    """Count-based HHI across mapped nodes. Unfilled zeros do not enter the share."""
    counts = occupancy[count_col].astype(float)
    mapped = occupancy.loc[counts > 0]
    return {
        "n_nodes": int(len(occupancy)),
        "n_mapped_nodes": int(len(mapped)),
        "mapped_org_count_sum": int(counts.sum()),
        "hhi_mapped": count_hhi(counts),
        "largest_node_share": float(counts.max() / counts.sum()) if counts.sum() else 0.0,
    }


def cooccurrence_table(pairs: pd.DataFrame) -> pd.DataFrame:
    """Pass through pair counts. Input must already be aggregated, with no firm ids."""
    required = {"hs4_a", "hs4_b", "firms"}
    missing = required - set(pairs.columns)
    if missing:
        raise ValueError(f"co-occurrence table missing {missing}")
    return pairs.sort_values(["hs4_a", "hs4_b"]).reset_index(drop=True)


def load_external_world_totals() -> pd.DataFrame | None:
    path = EXTERNAL_DIR / "world_hs6_exports_2024.csv"
    if not path.exists():
        return None
    return pd.read_csv(path)
