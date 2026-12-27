# Processed extracts (anonymized)

Pulled 27 December 2026 from the live harmonized production, trade, and firm-capability graph.

No organization names, contacts, or credentials.

| File | Grain | Source |
|------|-------|--------|
| `country_export_totals_2024.csv` | Country, 2024 goods exports | `market_facts.export_trade_value_usd`, HS2 rollup (`hs4_code` and `hs6_code` null) |
| `hs4_garment_exports_2024.csv` | Country x HS4, 2024 | Sum of HS6 rows (`dimensions.wco_hs6_code`) |
| `hs4_garment_exports_bd_path.csv` | Bangladesh HS4, 2023 and 2024 | Same HS6 sum |
| `bd_clothing_chapter_exports.csv` | Bangladesh HS2 clothing, 2023 and 2024 | HS2 rollup |
| `rmg_node_occupancy.csv` | Node counts | `value_chain_nodes` left join `value_chain_node_org_map` on `bd-rmg-apparel` |
| `rmg_hs_node_links.csv` | HS-to-node counts | `value_chain_hs_node_map` |
| `hs4_firm_counts.csv` | HS4 firm counts | `organization_hs_code_map` |
| `hs4_cooccurrence.csv` | HS4 pair counts | Same map, no firm identifiers |
| `smi2019_textile_apparel.csv` | BSIC4 GVA, output, intermediate cost | `smi2019_bsic4_*` |
| `customs_may2026_unit_values.csv` | HS2 x regime, May 2026 | `customs_import_invoice_value_bdt` / `customs_import_net_kg` |
| `atlas_pci_hs2012_2024.csv` | HS4 PCI | Atlas product rankings page, HS 2012, 2024 trade (external) |
| `provenance.json` | Pull date and limits | This folder |

RCA in this case uses the 18 dense reporters as the sample world. Garment HS6 rows for these five headings exist for those 18 countries only. That is not Atlas world trade.
