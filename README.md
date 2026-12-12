# Economic complexity methods (teaching replication)

**Question.** Can a small country-product export table recover the usual complexity objects (revealed comparative advantage, diversity, fitness, proximity), and when does the eigenvalue ranking lie?

**Answer, in one paragraph.** On an invented five-country matrix, R (`economiccomplexity`) and Python (numpy) agree on the M matrix. Fitness puts the machine-and-electronics country high and the oil-only country low. Eigenvalues on that 5-by-5 can flip the sign. On an 18-country 2024 HS4 extract (a convenience sample, not world trade), Bangladesh’s goods exports are about $58.8 billion and 86.6% clothing. Fitness treats that as a low-complexity specialist. Eigenvalue ECI ranks Bangladesh first. That rank is a sample artifact. It is not Harvard Atlas ECI, and it is not industrial strategy.

## What this is not

- Not Atlas of Economic Complexity rankings.
- Not a causal estimate of growth, training, or industrial policy.
- Not a Leontief value-added decomposition (no TiVA tables here).
- Stata snippets in comments are documentation. They were not run.

## Why these files

| File | Why it is here |
|------|----------------|
| `data/raw/toy_exports.csv` | Invented 5-country, 5-product table. Every clone can rerun it. |
| `data/raw/demo_exports_hs4_2024.csv` | Frozen 18-country, 2024, HS4 teaching extract (20,904 rows) from Moncho `export_trade_value_usd`. Dense reporters only. Germany and Korea are mostly absent. Source: OEC-style HS totals ingested into Moncho; this file is the demo slice, not a live database pull. |

Values are already US dollars. No FX conversion. Zeros in the matrix are true zeros after the country-product pivot, not missing trade. RCA is present when Balassa’s ratio is at least 1 (classic papers). The live Atlas from 2026 also uses a smooth 0-to-1 transform. This repo keeps the cutoff so the zeros stay visible.

## Assumptions

1. One row is a country, a product, a year, and a dollar value. Demo year is 2024. Toy has no year.
2. HS4 only. Do not mix HS6 of the same flow into the denominator.
3. The 18-country total is the “world” for demo RCA. That is the teaching failure mode.
4. Fitness is the economic story on both the toy and the demo. Eigenvalues are the check that can fail.

## How to run

Python 3.11+ and, for the R path, R 4.3+ with `economiccomplexity`, `fixest`, `jsonlite`, `ggplot2`.

```bash
python3 -m pip install -r requirements.txt
python3 src/01_ingest.py
python3 src/02_rca.py
python3 src/03_complexity.py
```

R (this laptop uses a user-space CRAN build; set `R_LIBS_USER` if needed):

```bash
Rscript src/02_rca.R
Rscript src/03_complexity.R
Rscript src/04_proximity_density.R
Rscript src/05_robustness.R
Rscript src/06_simulate_entry.R
```

Or `src/run_all.sh`. Expected assertion: toy M matrices from R and Python match. `05_robustness.R` writes fitness versus eigenvalue ranks for the demo and refuses to treat Bangladesh’s eigenvalue rank as a finding.

Committed JSON under `output/tables/` lets a reviewer read results without installing R.

## Pipeline

```
src/01_ingest.py              row counts, unique keys
src/02_rca.py / 02_rca.R      Balassa RCA, M at cutoff 1
src/03_complexity.R           fitness and eigenvalues
src/03_complexity.py          numpy second-eigenvector check (toy)
src/04_proximity_density.R    Hidalgo 2007 proximity and density
src/05_robustness.R           fitness vs eigenvalues; RCA 0.5 vs 1 on the toy
src/06_simulate_entry.R       fixest syntax on fake enter ~ density | country + product
                              (coefficient is not a finding)
```

## Papers

- Balassa (1965), revealed comparative advantage
- Hidalgo, Klinger, Barabasi, and Hausmann, *Science* (2007), product space
- Hidalgo and Hausmann, *PNAS* (2009), method of reflections / ECI
- Tacchella et al. (2012), fitness
- Santos Silva and Tenreyro, *REST* (2006), PPML (discussed, not estimated here)

Atlas: https://atlas.hks.harvard.edu/  
Author: Shazzad Hossain Mukit
