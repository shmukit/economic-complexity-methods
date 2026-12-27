# Optional world HS6 totals

Place a 2024 global HS6 export total file here if you have UN Comtrade or CEPII BACI world totals.

Expected columns:

`hs6,export_usd,year,source`

`src/complexity_metrics.py` will use it for a labeled world RCA. If the file is absent, Case 01 uses 18-country sample RCA and says so.

Do not invent a world total.
