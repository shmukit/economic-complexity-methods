# Economic complexity methods

This repository stores quantitative work on economic complexity: revealed comparative advantage, fitness, product space, and the country-product tables those objects sit on.

It is a case library, not a dashboard. Each applied folder asks a country-sector question, names the denominator, and writes the limit next to the number. Later sectors reuse the same functions. They do not copy a new RCA script.

**What is here now.** A teaching replication (practice table plus an 18-country 2024 HS4 extract). A small Python library for harmonization, Balassa RCA, and figures. Case 01: Bangladesh garment upgrading (27 December 2026). Agro-processing is listed as Case 02 and has no numbers yet.

**What this is not.** Not Harvard Atlas rankings. Not a causal estimate of growth, training, or industrial policy. Not a Leontief value-added table.

## Layout

| Path | Role |
|------|------|
| `src/01_ingest.py` … `src/06_simulate_entry.R` | Teaching pipeline. Practice table and 18-country HS4 demo. |
| `src/harmonization.py`, `complexity_metrics.py`, `plotting.py` | Shared library for applied cases. |
| `sql/` | Documented extracts. Credentials stay out of the repo. |
| `data/raw/` | Frozen teaching tables. |
| `data/processed_extracts/` | Anonymized case extracts (counts, values, ratios). No firm names. |
| `data/external_benchmarks/` | Optional world HS6 totals. Absent means sample RCA, labeled as such. |
| `cases/` | One folder per applied question. Memo, notebook, figures. |

A new case gets a folder `cases/NN_short_slug/`, reads the shared library, and keeps HS4 teaching rows out of an HS6 denominator.

## Cases

| Case | Status |
|------|--------|
| [01 Bangladesh RMG upgrading](cases/01_bangladesh_rmg_upgrading/policy_memo.md) | Memo, two charts, notebook, 27 December 2026 extracts |
| 02 Agro-processing | Planned. No numbers in this repo yet. |

### Case 01

Bangladesh already exports T-shirts, coated garments, and intimate apparel. HS 6112 and HS 6113 are the thinner nearby sewing lines. Atlas PCI for those headings stays below zero. Empty RMG nodes are unfilled tags.

Live occupancy on 27 December 2026: 2,884 edges, 2,883 distinct firms; 2,661 on cut-make-trim; 223 on pre-consumer waste; ten nodes unfilled. HS-to-node links on the chain are 21 (the full HS-node map has 82 rows across chains).

```bash
python3 src/run_case01.py
```

Notebook: `cases/01_bangladesh_rmg_upgrading/analysis.ipynb`. Figures: `cases/01_bangladesh_rmg_upgrading/figures/`.

RCA in this case is Balassa on the same 18 dense reporters as the teaching extract. It is not world RCA. World RCA needs `data/external_benchmarks/world_hs6_exports_2024.csv`. The loader does not invent that file.

## Shared library

| File | Role |
|------|------|
| `src/harmonization.py` | WCO HS6 and stored HS4 keys; BSIC to ISIC numeric from a crosswalk row |
| `src/complexity_metrics.py` | Balassa RCA (`sample` or `world`), count-based HHI, co-occurrence pass-through |
| `src/plotting.py` | Matplotlib defaults for case figures |
| `sql/extract_panel_rca.sql` | 18-country HS6 panel and HS2 country totals |
| `sql/extract_sector_chains.sql` | Occupancy, HS-to-node links, SMI, customs unit values |

Do not mix HS4 teaching rows with HS6 case rows in one denominator.

## Teaching replication

**Question.** Can a small country-product export table recover RCA, diversity, fitness, and proximity, and when does the eigenvalue ranking lie?

**Answer.** On an invented five-country matrix, R (`economiccomplexity`) and Python (numpy) agree on the M matrix. Fitness puts the machine-and-electronics country high and the oil-only country low. Eigenvalues on that 5-by-5 can flip the sign. On an 18-country 2024 HS4 extract (a convenience sample, not world trade), Bangladesh’s goods exports are about $58.8 billion and 86.6% clothing. Fitness treats that as a low-complexity specialist. Eigenvalue ECI ranks Bangladesh first. That rank is a sample artifact. It is not Atlas ECI, and it is not industrial strategy.

| File | Why it is here |
|------|----------------|
| `data/raw/practice_exports.csv` | Invented 5-country, 5-product table. Every clone can rerun it. |
| `data/raw/demo_exports_hs4_2024.csv` | Frozen 18-country, 2024, HS4 teaching extract (20,904 rows). Dense reporters only. Germany and Korea are mostly absent. |

Values are already US dollars. No FX conversion. Zeros in the matrix are true zeros after the country-product pivot, not missing trade. RCA is present when Balassa’s ratio is at least 1. The 18-country total is the “world” for demo RCA. That is the teaching failure mode.

The 18 dense reporters are Australia, Bangladesh, Canada, China, India, Indonesia, Japan, Malaysia, Pakistan, Philippines, Qatar, Saudi Arabia, Singapore, Sri Lanka, Thailand, United Arab Emirates, United States, and Vietnam.

### How to run

Python 3.11+ and, for the R path, R 4.3+ with `economiccomplexity`, `fixest`, `jsonlite`, `ggplot2`.

```bash
python3 -m pip install -r requirements.txt
python3 src/01_ingest.py
python3 src/02_rca.py
python3 src/03_complexity.py
```

```bash
Rscript src/02_rca.R
Rscript src/03_complexity.R
Rscript src/04_proximity_density.R
Rscript src/05_robustness.R
Rscript src/06_simulate_entry.R
```

Or `src/run_all.sh`. Expected assertion: practice-table M matrices from R and Python match. `05_robustness.R` writes fitness versus eigenvalue ranks for the demo and refuses to treat Bangladesh’s eigenvalue rank as a finding.

Committed JSON under `output/tables/` lets a reviewer read results without installing R.

```
src/01_ingest.py              row counts, unique keys
src/02_rca.py / 02_rca.R      Balassa RCA, M at cutoff 1
src/03_complexity.R           fitness and eigenvalues
src/03_complexity.py          numpy second-eigenvector check (practice table)
src/04_proximity_density.R    Hidalgo 2007 proximity and density
src/05_robustness.R           fitness vs eigenvalues; RCA 0.5 vs 1 on the practice table
src/06_simulate_entry.R       fixest syntax on fake enter ~ density | country + product
                              (coefficient is not a finding)
```

Stata snippets in comments are documentation. They were not run.

## Papers

- Balassa (1965), revealed comparative advantage
- Hidalgo, Klinger, Barabasi, and Hausmann, *Science* (2007), product space
- Hidalgo and Hausmann, *PNAS* (2009), method of reflections / ECI
- Tacchella et al. (2012), fitness
- Santos Silva and Tenreyro, *REST* (2006), PPML (discussed, not estimated here)

Atlas: https://atlas.hks.harvard.edu/  
Author: Shazzad Hossain Mukit
