# Codebook

## `data/raw/practice_exports.csv`

Invented. Not a real trade file.

| column | meaning |
|--------|---------|
| country | Place name (Alpha, Beta, Gamma, Delta, Epsilon) |
| product | Activity name (rice, garments, electronics, oil, machines) |
| value | Export value in arbitrary units |

## `data/raw/demo_exports_hs4_2024.csv`

Teaching extract. 18 countries, year 2024, HS 4-digit goods exports.

| column | meaning |
|--------|---------|
| country | Exporter name as stored in Moncho |
| hs4 | HS4 code as stored (OEC composite IDs; last four digits are the heading) |
| hs4_name | Product title |
| hs2 | Chapter id as stored (last two digits are the chapter) |
| hs2_name | Chapter title |
| value | Export value, US dollars |

Not world trade. Not Atlas ECI. Do not mix with HS6 rows of the same flow.

## `data/processed_extracts/` (Case 01)

Anonymized live pull, 27 December 2026. Counts, values, and ratios only. No organization names.

RCA for the case uses the 18 dense reporters as the sample world, on HS6 rows summed to HS4. That denominator is separate from this teaching HS4 file. Do not mix the two in one Balassa ratio.

Optional world totals live in `data/external_benchmarks/`. If that file is absent, Case 01 stays on sample RCA.

## Derived

| object | rule |
|--------|------|
| RCA | (country share of product p) / (sample share of product p) |
| M | 1 if RCA >= 1, else 0 |
| diversity | row sum of M |
| ubiquity | column sum of M |
| fitness | `economiccomplexity::complexity_measures(..., method = "fitness")` |
| eigenvalue ECI/PCI | same, `method = "eigenvalues"`; sign can flip |
| proximity | Hidalgo 2007 minimum of the two conditional co-export probabilities |
| density | average proximity of a missing product to the country’s current M row |
