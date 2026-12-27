#!/usr/bin/env python3
"""R and Python must agree on the practice-table M matrix."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "output" / "tables"


def m_from(path: Path, key: str = "matrix_m") -> dict:
    raw = json.loads(path.read_text(encoding="utf-8"))[key]
    out = {}
    for c, row in raw.items():
        out[c] = {p: int(float(v)) for p, v in row.items()}
    return out


def main() -> None:
    py = m_from(TABLES / "practice_rca_python.json")
    r = m_from(TABLES / "practice_rca_r.json")
    countries = sorted(set(py) | set(r))
    assert countries == sorted(py) == sorted(r), (list(py), list(r))
    for c in countries:
        if py[c] != r[c]:
            raise SystemExit(f"M mismatch for {c}: python={py[c]} r={r[c]}")
    print("assert: practice-table M matrices match (R and Python)")


if __name__ == "__main__":
    main()
