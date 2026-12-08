# Synthetic dataset

The dashboards in `dashboards/` are reproduced on a **fully synthetic, anonymized** dataset.
The workbook itself (`marketshare_synthetic.xlsx`) is **kept locally only** — it is
`.gitignore`d so no binary/embedded data is committed. Its tables are exported to the
committed CSVs in [`../../dashboards/data/`](../../dashboards/data/), which is what the
Power BI report (`dashboards/powerbi/powerbi_anonimizado.pbix`) and the apps actually read — the
workbook is not needed to open or refresh any of them. This file documents what it
contains so the model is understandable from the repo alone.

## Workbook contents

**Dimensions**
- `DIM_CALENDAR` — monthly grain, 55 periods (2022-01 – 2026-07); year/quarter/month,
  ISO week, last-year shifts, current-month/year flags.
- `DIM_PROD` — 120 products: `Product`, `Brand`, `Sub Brand`, `Manufacturer`,
  `Business Area`/`Business Sub Area`, `Category`/`Sub Category`, `Market`, `Format`,
  `Etapas`, `Product Pack` (+ `Conversor LKG`, `CUnits` used to derive volume/units).
- `DIM_CHANNEL` — `Channel`, `SubChannel`, `Type Channel` (Online/Offline).
- `DIM_UNITS` — 4 measures: `Volumen Kg`, `Valor €`, `Unidades`, `Volumen L` (`KPI Flag`).
- `DIM_SALES_TYPE`, `DIM_SOURCE`, `DIM_CATEGORY`.
- `DIM_COUNTRY` — España (ES) / Portugal (PT); the country of each fact combo's origin
  panel. Added by [`add_country_split.py`](add_country_split.py): ~70 % of market value
  → ES, ~30 % → PT, deterministic per product×channel×sales-type×pack (never per
  period/measure), stratified per manufacturer so every company trades in both countries.

**Facts**
- `FACT_TABLE` — ~127k rows at the grain
  `Period × Product × Channel × Sales Type × KPI Flag × Category` with `KPI Value`,
  populated for all 4 KPI flags. Volume (L) is derived as Volume (Kg) × `Conversor LKG`;
  Units as Volume (Kg) ÷ unit weight (parsed from `Format`). 2025–2026 values are
  generated from the same month of the prior year (~3 % YoY drift + per-combo noise).
  **Four recent company-months exactly repeat their prior month on purpose** (Compañía 13
  @ 2026-07, 04 @ 2026-05, 01 @ 2026-02, 05 @ 2025-10) so the dashboards' orange
  "no change" state is reachable with the MES window. Because the country assignment is
  period-independent, these demo cases survive under the ES / PT / Ambos filters alike.
  Carries a `Country ID` FK (see `DIM_COUNTRY`).
- `FACT_BIRTH_RATE` — monthly context series (`Year`, `Month Short`, `KPI Value`,
  `Period ID`, `Country ID`); one row per calendar month **and country** (ES = the
  original series, PT derived from it with a lower level, shifted seasonality and seeded
  noise), synthetic birth-rate values (~6–8). Joins the
  model **only** through `DIM_CALENDAR[Period ID]` (no other dimension). Covers the same
  range as the calendar (202201–202607) so every row resolves.

> The dimensions were extended (Manufacturer, Sub Category/Brand, Market, channel
> hierarchy, KPI Flag label) so the original DAX in `../../dashboards/powerbi/dax/` runs unchanged.

The workbook is **data only**. Selection/helper tables, field parameters and measures are
**not** here — they belong in the model as DAX and live in
[`../../dashboards/powerbi/dax/`](../../dashboards/powerbi/dax/). (Field parameters and calculated tables are DAX
artifacts, not ingested data, so keeping them out of the spreadsheet keeps the dataset clean.)

All values are generated; brands (`BrandA…E`, `Private Label`), products (`Product_001…`)
and sources (`Panel A/B/Internal`) are placeholders. No real data.

## Notes

- Referential integrity verified (every fact key resolves to its dimension; no orphans,
  nulls or negatives) after the extension.
