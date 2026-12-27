-- 2024 WCO HS6 export panel for the 18 dense reporters.
-- Replace the IN list if a later case uses a different reporter set.
-- HS2 country totals use rollup rows (hs4_code and hs6_code null).
-- Product rows sum dimensions.wco_hs6_code. Do not mix the two grains in one SUM.

-- :hs_prefixes  example ('6109','6112','6113','6210','6212')
-- Output is aggregated. No organization names.

WITH reporters AS (
  SELECT unnest(ARRAY[
    'Australia','Bangladesh','Canada','China','India','Indonesia','Japan',
    'Malaysia','Pakistan','Philippines','Qatar','Saudi Arabia','Singapore',
    'Sri Lanka','Thailand','United Arab Emirates','United States','Vietnam'
  ]) AS country
),
country_totals AS (
  SELECT f.country, SUM(f.value::numeric) AS export_usd
  FROM market_facts f
  JOIN reporters r ON r.country = f.country
  WHERE f.year = 2024
    AND f.metric_key = 'export_trade_value_usd'
    AND f.dimensions->>'hs4_code' IS NULL
    AND f.dimensions->>'hs6_code' IS NULL
  GROUP BY f.country
),
product_exports AS (
  SELECT
    f.country,
    LEFT(f.dimensions->>'wco_hs6_code', 4) AS hs4,
    SUM(f.value::numeric) AS export_usd
  FROM market_facts f
  JOIN reporters r ON r.country = f.country
  WHERE f.year = 2024
    AND f.metric_key = 'export_trade_value_usd'
    AND f.dimensions->>'wco_hs6_code' IS NOT NULL
    AND LEFT(f.dimensions->>'wco_hs6_code', 4) IN ('6109','6112','6113','6210','6212')
  GROUP BY f.country, LEFT(f.dimensions->>'wco_hs6_code', 4)
)
SELECT 'country_total' AS grain, country, NULL::text AS hs4, export_usd
FROM country_totals
UNION ALL
SELECT 'hs4_from_hs6' AS grain, country, hs4, export_usd
FROM product_exports
ORDER BY 1, 2, 3;

-- Governed RMG HS6 list (210 codes on ready-made-garments-rmg):
-- SELECT sector_slug, scheme, code
-- FROM sector_hscode_links
-- WHERE sector_slug = 'ready-made-garments-rmg';
