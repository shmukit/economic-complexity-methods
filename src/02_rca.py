#!/usr/bin/env python3
"""Balassa RCA and M matrix at cutoff 1 for the practice table (and demo diversity)."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "tables"
COUNTRIES = ["Alpha", "Beta", "Gamma", "Delta", "Epsilon"]
PRODUCTS = ["rice", "garments", "electronics", "oil", "machines"]


def rca_matrix(x: np.ndarray) -> np.ndarray:
    country_tot = x.sum(axis=1, keepdims=True)
    product_tot = x.sum(axis=0, keepdims=True)
    world = x.sum()
    share_c = np.divide(x, country_tot, out=np.zeros_like(x), where=country_tot != 0)
    share_w = np.divide(product_tot, world, out=np.zeros_like(product_tot), where=world != 0)
    return np.divide(share_c, share_w, out=np.zeros_like(x), where=share_w != 0)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    X = np.zeros((5, 5))
    with (ROOT / "data" / "raw" / "practice_exports.csv").open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            i = COUNTRIES.index(r["country"])
            j = PRODUCTS.index(r["product"])
            X[i, j] = float(r["value"])
    r = rca_matrix(X)
    m = (r >= 1.0).astype(int)
    out = {
        "rca_cutoff": 1,
        "rca": {c: dict(zip(PRODUCTS, row.tolist())) for c, row in zip(COUNTRIES, r)},
        "matrix_m": {c: dict(zip(PRODUCTS, row.tolist())) for c, row in zip(COUNTRIES, m)},
        "diversity": dict(zip(COUNTRIES, m.sum(axis=1).tolist())),
        "ubiquity": dict(zip(PRODUCTS, m.sum(axis=0).tolist())),
    }
    dest = OUT / "practice_rca_python.json"
    dest.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("wrote", dest)
    print("M\n", m)
    print("diversity", out["diversity"])

    # Demo: diversity only (full eig is in the R path).
    by_c: dict[str, float] = defaultdict(float)
    by_cp: dict[tuple[str, str], float] = defaultdict(float)
    with (ROOT / "data" / "raw" / "demo_exports_hs4_2024.csv").open(
        newline="", encoding="utf-8"
    ) as f:
        for r in csv.DictReader(f):
            v = float(r["value"])
            by_c[r["country"]] += v
            by_cp[(r["country"], r["hs4"])] += v
    world = sum(by_c.values())
    products = sorted({p for _, p in by_cp})
    countries = sorted(by_c)
    diversity = {}
    for c in countries:
        n = 0
        for p in products:
            x = by_cp.get((c, p), 0.0)
            num = x / by_c[c] if by_c[c] else 0.0
            den = sum(by_cp.get((cc, p), 0.0) for cc in countries) / world
            if den and (num / den) >= 1:
                n += 1
        diversity[c] = n
    (OUT / "demo_diversity_python.json").write_text(
        json.dumps({"rca_cutoff": 1, "n_countries": 18, "diversity": diversity}, indent=2),
        encoding="utf-8",
    )
    print("Bangladesh diversity", diversity.get("Bangladesh"), "China", diversity.get("China"))


if __name__ == "__main__":
    main()
