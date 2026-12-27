-- Parameterized by sector value-chain id. Case 01 uses 'bd-rmg-apparel'.
-- Aggregates only. No organization names.

-- Nodes and mapped operator counts
SELECT
  n.value_chain_id,
  n.label AS node_label,
  n.node_kind,
  COUNT(m.organization_id) AS org_edges,
  COUNT(DISTINCT m.organization_id) AS distinct_orgs
FROM value_chain_nodes n
LEFT JOIN value_chain_node_org_map m ON m.node_id = n.id
WHERE n.value_chain_id = 'bd-rmg-apparel'  -- :value_chain_id
GROUP BY n.value_chain_id, n.label, n.node_kind
ORDER BY org_edges DESC, n.label;

-- HS-to-node links (live RMG count is 21, not 33)
SELECT
  n.label AS node_label,
  COUNT(*) AS hs_links
FROM value_chain_hs_node_map h
JOIN value_chain_nodes n ON n.id = h.node_id
WHERE h.value_chain_id = 'bd-rmg-apparel'  -- :value_chain_id
GROUP BY n.label
ORDER BY hs_links DESC;

-- SMI 2019 textile and apparel (BSIC 13 and 14). Grain is BSIC4, year 2019.
SELECT
  dimensions->>'bsic4_code' AS bsic4,
  dimensions->>'bsic_description_en' AS description,
  metric_key,
  value::numeric AS million_taka
FROM market_facts
WHERE country = 'Bangladesh'
  AND year = 2019
  AND metric_key IN (
    'smi2019_bsic4_gva',
    'smi2019_bsic4_gross_output',
    'smi2019_bsic4_intermediate_cost'
  )
  AND dimensions->>'bsic4_code' IN ('1311','1312','1313','1410','1430');

-- BSIC2 13 and 14 to ISIC numeric (same digits) and RMG sector slug
SELECT from_scheme, from_code, bbs_isic_numeric, mapping_type, to_moncho_sector_slug
FROM taxonomy_crosswalk_links
WHERE from_scheme = 'bsic'
  AND from_code IN ('13','14');

-- May 2026 HS8 import unit values by chapter and customs regime
SELECT
  LEFT(v.dimensions->>'hs8_code', 2) AS hs2,
  v.dimensions->>'customs_regime' AS regime,
  COUNT(*) AS n_hs8,
  SUM(v.value::numeric) AS invoice_bdt,
  SUM(q.value::numeric) AS net_kg,
  SUM(v.value::numeric) / NULLIF(SUM(q.value::numeric), 0) AS bdt_per_kg
FROM market_facts v
JOIN market_facts q
  ON q.country = v.country
 AND q.year = v.year
 AND q.dimensions->>'hs8_code' = v.dimensions->>'hs8_code'
 AND q.dimensions->>'customs_regime' = v.dimensions->>'customs_regime'
 AND q.metric_key = 'customs_import_net_kg'
WHERE v.country = 'Bangladesh'
  AND v.year = 2026
  AND v.metric_key = 'customs_import_invoice_value_bdt'
  AND LEFT(v.dimensions->>'hs8_code', 2) IN ('52','54','55','58','60')
  AND v.value::numeric > 0
  AND q.value::numeric > 0
GROUP BY 1, 2
ORDER BY 1, 2;
