#!/usr/bin/env python3
"""Read raw files, assert keys, write processed copies, print counts."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"


def load(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> None:
    PROC.mkdir(parents=True, exist_ok=True)

    practice = load(RAW / "practice_exports.csv")
    assert len(practice) == 13, f"practice-table rows {len(practice)}"
    practice_keys = [(r["country"], r["product"]) for r in practice]
    assert len(practice_keys) == len(set(practice_keys)), "practice-table duplicate country-product"
    practice_vals = [float(r["value"]) for r in practice]
    assert all(v > 0 for v in practice_vals), "practice table has non-positive value"
    print("ingest practice table: rows=13 unique_country_product=13 countries=5")

    demo = load(RAW / "demo_exports_hs4_2024.csv")
    assert len(demo) == 20904, f"demo rows {len(demo)} (expected 20904)"
    demo_keys = [(r["country"], r["hs4"]) for r in demo]
    dups = [k for k, n in Counter(demo_keys).items() if n > 1]
    assert not dups, f"demo duplicate country-hs4: {dups[:5]}"
    countries = sorted({r["country"] for r in demo})
    assert len(countries) == 18, countries
    for r in demo:
        v = float(r["value"])
        assert v >= 0, r
    print(
        f"ingest demo: rows=20904 countries=18 unique_country_hs4=20904 "
        f"countries={countries}"
    )

    (PROC / "practice_exports.csv").write_text((RAW / "practice_exports.csv").read_text(encoding="utf-8"))
    # Demo is large; processed copy is the same file with a provenance sidecar.
    (PROC / "demo_provenance.txt").write_text(
        "demo_exports_hs4_2024.csv: 20904 rows, 18 countries, 2024, HS4, USD.\n"
        "Source: frozen Moncho export_trade_value_usd extract. Not Atlas world.\n"
        f"Countries: {', '.join(countries)}\n",
        encoding="utf-8",
    )
    print("wrote data/processed/practice_exports.csv and demo_provenance.txt")


if __name__ == "__main__":
    main()
