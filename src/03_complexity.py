#!/usr/bin/env python3
"""Numpy second-eigenvector ECI/PCI on the practice table. Sign flipped toward diversity."""

from __future__ import annotations

import csv
import json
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


def eci_pci(m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    diversity = m.sum(axis=1)
    ubiquity = m.sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        m_tilde = np.nan_to_num(m / diversity[:, None])
        w = np.nan_to_num((m_tilde / ubiquity) @ m.T)
    eigvals, eigvecs = np.linalg.eig(w)
    order = np.argsort(eigvals.real)[::-1]
    eci = eigvecs[:, order[1]].real
    if np.corrcoef(eci, diversity)[0, 1] < 0:
        eci = -eci
    eci = (eci - eci.mean()) / eci.std(ddof=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        pci = np.nan_to_num((m.T / ubiquity[:, None]) @ eci)
    pci = (pci - pci.mean()) / pci.std(ddof=0)
    return eci, pci


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    X = np.zeros((5, 5))
    with (ROOT / "data" / "raw" / "practice_exports.csv").open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            X[COUNTRIES.index(r["country"]), PRODUCTS.index(r["product"])] = float(r["value"])
    m = (rca_matrix(X) >= 1).astype(float)
    eci, pci = eci_pci(m)
    out = {
        "engine": "numpy",
        "note": "Second eigenvector, sign flipped toward diversity. Compare with R fitness.",
        "eci": dict(zip(COUNTRIES, eci.tolist())),
        "pci": dict(zip(PRODUCTS, pci.tolist())),
        "matrix_m": {c: dict(zip(PRODUCTS, row.tolist())) for c, row in zip(COUNTRIES, m)},
    }
    dest = OUT / "practice_eigen_python.json"
    dest.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("wrote", dest)
    print("ECI", {k: round(v, 4) for k, v in out["eci"].items()})


if __name__ == "__main__":
    main()
