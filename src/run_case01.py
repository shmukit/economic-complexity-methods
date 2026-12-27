#!/usr/bin/env python3
"""Build Case 01 tables and two memo figures from processed extracts."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from complexity_metrics import balassa_rca, cooccurrence_table, node_concentration
from plotting import apply_style, save_fig

EXTRACT = ROOT / "data" / "processed_extracts"
CASE = ROOT / "cases" / "01_bangladesh_rmg_upgrading"
FIG = CASE / "figures"
PEERS = ["Bangladesh", "Vietnam", "India", "Malaysia"]
HS_ORDER = ["6109", "6212", "6210", "6112", "6113"]
SHORT = {
    "6109": "T-shirts\n6109",
    "6212": "Bras\n6212",
    "6210": "Coated garments\n6210",
    "6112": "Track suits\n6112",
    "6113": "Knit coated\n6113",
}


def main() -> None:
    apply_style()
    FIG.mkdir(parents=True, exist_ok=True)

    totals = pd.read_csv(EXTRACT / "country_export_totals_2024.csv")
    exports = pd.read_csv(EXTRACT / "hs4_garment_exports_2024.csv")
    exports["hs4"] = exports["hs4"].astype(str)
    rca = balassa_rca(exports, totals, mode="sample")
    rca.to_csv(CASE / "rca_18country.csv", index=False)

    pci = pd.read_csv(EXTRACT / "atlas_pci_hs2012_2024.csv")
    pci["hs4"] = pci["hs4"].astype(str)

    occ = pd.read_csv(EXTRACT / "rmg_node_occupancy.csv")
    conc = node_concentration(occ)
    pairs = cooccurrence_table(pd.read_csv(EXTRACT / "hs4_cooccurrence.csv"))
    pairs.to_csv(CASE / "hs4_cooccurrence.csv", index=False)

    customs = pd.read_csv(EXTRACT / "customs_may2026_unit_values.csv")
    smi = pd.read_csv(EXTRACT / "smi2019_textile_apparel.csv")
    path = pd.read_csv(EXTRACT / "hs4_garment_exports_bd_path.csv")
    path["hs4"] = path["hs4"].astype(str)
    chapters = pd.read_csv(EXTRACT / "bd_clothing_chapter_exports.csv")

    (CASE / "node_concentration.json").write_text(
        json.dumps(conc, indent=2), encoding="utf-8"
    )

    _fig1(rca, pci)
    _fig2(occ)

    summary = {
        "rca_mode": "18-country sample",
        "bangladesh_rca": {
            str(r.hs4): round(float(r.rca), 2)
            for r in rca.loc[rca.country == "Bangladesh"].itertuples()
        },
        "node_concentration": conc,
        "customs_bond_share_54_55_58_60": _bond_share(customs, ["54", "55", "58", "60"]),
        "clothing_share_2024": _clothing_share(chapters, 2024),
        "smi2019_gva_million_taka": {
            str(int(r.bsic4)): float(r.million_taka)
            for r in smi.loc[smi.metric == "smi2019_bsic4_gva"].itertuples()
        },
        "bd_export_path_usd": {
            f"{int(r.hs4)}_{int(r.year)}": float(r.export_usd) for r in path.itertuples()
        },
    }
    (CASE / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("wrote", CASE / "summary.json")
    print("Bangladesh RCA", summary["bangladesh_rca"])
    print("HHI mapped", conc["hhi_mapped"])
    print("bond share 54/55/58/60", summary["customs_bond_share_54_55_58_60"])
    print("clothing share 2024", summary["clothing_share_2024"])


def _bond_share(customs: pd.DataFrame, chapters: list[str]) -> float:
    sub = customs.loc[customs.hs2.astype(str).isin(chapters)]
    bond = sub.loc[sub.regime == "im7_bond", "invoice_bdt"].sum()
    total = sub["invoice_bdt"].sum()
    return float(bond / total) if total else 0.0


def _clothing_share(chapters: pd.DataFrame, year: int) -> float:
    y = chapters.loc[chapters.year == year]
    knit = float(y.loc[y.hs2_name == "Knitted clothing", "export_usd"].sum())
    woven = float(y.loc[y.hs2_name == "Non-knitted clothing", "export_usd"].sum())
    total = float(y.loc[y.hs2_name == "Goods total HS2 rollup", "export_usd"].sum())
    return (knit + woven) / total if total else 0.0


def _fig1(rca: pd.DataFrame, pci: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    peer_colors = {
        "Bangladesh": "#1d4ed8",
        "Vietnam": "#ea580c",
        "India": "#0f766e",
        "Malaysia": "#6b7280",
    }
    x = list(range(len(HS_ORDER)))
    width = 0.18
    for i, peer in enumerate(PEERS):
        vals = []
        for hs in HS_ORDER:
            row = rca.loc[(rca.country == peer) & (rca.hs4.astype(str) == hs)]
            vals.append(float(row.rca.iloc[0]) if len(row) else 0.0)
        offset = (i - 1.5) * width
        ax.bar([p + offset for p in x], vals, width=width, label=peer, color=peer_colors[peer])
    ax.axhline(1.0, color="#111827", linewidth=0.8, linestyle=":")
    labels = []
    for hs in HS_ORDER:
        p = pci.loc[pci.hs4 == hs, "pci"]
        pci_txt = f"{float(p.iloc[0]):.2f}" if len(p) else ""
        labels.append(f"{SHORT[hs]}\nPCI {pci_txt}")
    ax.set_xticks(x, labels)
    ax.set_ylabel("RCA (18-country 2024 HS6 sample)")
    ax.set_title("Sample RCA in nearby garment lines. Atlas PCI stays below zero.")
    ax.legend(frameon=False, ncol=4, loc="upper right")
    save_fig(fig, FIG / "fig1_rmg_rca_gap.png")
    print("wrote", FIG / "fig1_rmg_rca_gap.png")


def _fig2(occ: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    df = occ.sort_values("distinct_orgs", ascending=True)
    colors = ["#9ca3af" if n == 0 else "#1d4ed8" for n in df.distinct_orgs]
    ax.barh(df.node_label, df.distinct_orgs, color=colors)
    ax.set_xlabel("Mapped firms (directory fill, not a mill census)")
    ax.set_title("Mapped operators sit on sewing and waste. Grey bars are unfilled tags.")
    save_fig(fig, FIG / "fig2_rmg_node_bottlenecks.png")
    print("wrote", FIG / "fig2_rmg_node_bottlenecks.png")


if __name__ == "__main__":
    main()
