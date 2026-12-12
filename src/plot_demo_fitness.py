#!/usr/bin/env python3
"""One figure: demo fitness ranks. Not Atlas ECI."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
src = ROOT / "output" / "tables" / "demo_complexity_r.json"
dest = ROOT / "output" / "figures" / "demo_fitness.png"


def main() -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = json.loads(src.read_text(encoding="utf-8"))
    fit = {k: float(v) for k, v in data["fitness"].items()}
    names = sorted(fit, key=fit.get, reverse=True)
    vals = [fit[n] for n in names]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(range(len(names) - 1, -1, -1), vals, color="#ea580c")
    ax.set_yticks(range(len(names) - 1, -1, -1), labels=names)
    ax.set_xlabel("Fitness (18-country 2024 HS4 teaching sample)")
    ax.set_title("Fitness is the economic story on this sample, not eigenvalue ECI")
    fig.tight_layout()
    fig.savefig(dest, dpi=140)
    print("wrote", dest)


if __name__ == "__main__":
    main()
