# CLAUDE.md — Iberia Market-Share DWH

Project context for AI assistants working in this repo. Everything here is **anonymized
and synthetic** — safe to read/share. Spanish is the working language of the dashboards.

## What this is
Portfolio project of a **Data Engineer / Data Analyst**: an end-to-end market-share
analytics stack (FMCG / specialized nutrition) for two markets — **Spain (ES)** and
**Portugal (PT)** — reconstructed as an **anonymized reference implementation** of real work.
No real company, client, provider or figure is included.

## Repository layout
```
sql/                     Snowflake medallion DWH (Bronze STG -> Silver DWH/TRA -> Gold DMT)
  01_silver_dwh/ pt|es   STG -> DWH fact normalization (per panel)
  02_silver_tra/ pt|es   transformations: unions, product master, mappings
  03_gold_dmt/   pt|es   data marts
  04_gold_star_schema/   build of the BI consumption star schema (matches dashboards/data)
  99_shared/             conformed dims (calendar, units)
  dax/                   01 _AuxPeriod · 02 field parameters · 03 the 87 measures + bulk .csx
dashboards/              BI layer on the synthetic data — Power BI + 3 comparable builds
  powerbi/               powerbi_anonimizado.pbix (the report) + model as DAX + notes
  data/                  star schema exported to CSV (synthetic, committed)
  streamlit/             Python app (Market Data SN) — built & tested
  evidence/              BI-as-code (SQL + Markdown)
  looker-studio/         no-code build kit + make_flat_fact.py (generates the flat CSV)
data/synthetic/          source workbook (gitignored) + README documenting it
```

## Sources / panels (anonymized)
PT: `PANEL_A` (milk+food), `PANEL_B`, `PANEL_C`, `PANEL_D` (mass/pharmacy/metabolics).
ES: `PANEL_E` (pharma+others), `PANEL_F`, `PANEL_G`, `PANEL_H`, `PANEL_I` (sell-in).
All are licensed market panels in reality → kept generic. Infra/schema names are generic
(`BRONZE_STG`, `SILVER_DWH`, `SILVER_TRA`, `GOLD_DMT`).

## Dashboard star schema (the data the dashboards consume)
The synthetic dataset (`dashboards/data/*.csv`, generated to mirror the Power BI model),
covering **2022-01 → 2026-07** (55 monthly periods):
- **FACT_TABLE** (~127k rows): `Period ID, Product ID, Channel ID, Sales Type ID,
  KPI Flag ID, Category ID, Country ID, Product Pack, KPI Value` — 4 KPI flags populated.
- **DIM_COUNTRY** (ES=1 España, PT=2 Portugal): country split ~70 % ES / ~30 % PT **by
  value**, assigned deterministically per product×channel×sales-type×pack combo (never per
  period or measure) and stratified per manufacturer (all 19 companies trade in both).
  "Ambos" therefore equals the pre-split model exactly, and the orange demo cases below
  hold under ES / PT / Ambos alike. Regenerate with
  `python data/synthetic/add_country_split.py` (idempotent; also updates the local
  workbook).
- **Orange demo cases**: four recent company-months are exact repeats of their prior
  month (all KPI flags), so the "no change" orange state is reachable with the MES
  window: Compañía 13 @ 2026-07, Compañía 04 @ 2026-05, Compañía 01 @ 2026-02,
  Compañía 05 @ 2025-10. Don't "fix" these as anomalies — they are intentional.
- **FACT_BIRTH_RATE**: `Year, Month Short, KPI Value, Period ID, Country ID` — context
  series per country (ES = original, PT = derived), joined via `DIM_CALENDAR[Period ID]`
  and `DIM_COUNTRY`.
- **DIM_PROD** (120, 19 companies, focal = `Compañía SN`): Product, Brand, Sub Brand,
  Manufacturer, Business Area/Sub Area, Category/Sub Category, Market, Format, Etapas,
  Conversor LKG, CUnits…
- **DIM_CHANNEL**: Channel, SubChannel, Type Channel. **DIM_UNITS**: 4 metrics
  (Volumen Kg, Valor €, Unidades, Volumen L) via `KPI Flag`. Plus DIM_CALENDAR,
  DIM_CATEGORY (→ DIM_SOURCE), DIM_SALES_TYPE.

## Power BI model (real DAX, anonymized)
Dynamic period framework: `_AuxPeriod` selector (MES/L4M/YTD/TAM) drives `...Período Switch`
measures with `-1`/`LY` variants. Market Share = share within `Manufacturer`; BPS = share
delta ×10 000; %Peso = weight vs the field-parameter total. 87 measures + 6 field parameters
in `dashboards/powerbi/dax/` (bulk-create with `tabular_editor_bulk.csx`).
- **`dashboards/powerbi/powerbi_anonimizado.pbix`** is committed (exception in `.gitignore`). Its Power
  Query reads the CSVs from GitHub raw via the `RutaDatos` parameter + `LeerCsv` function —
  never point it at a local path (it would leak the machine's user folder into the repo).
- **Period rules (client-defined, keep them)**: L3M and L4M compare with the 3/4 months
  immediately before (`Ventas L3M LY` keeps its legacy name but is the previous block). MES
  is compared with the same month last year in Vista General (period chart, company table,
  Top 7) and Segmento; the BPS card uses BPS Mes (vs previous month). Streamlit
  (`core.prev_window(..., mes_ly=True)`) and Evidence replicate this; figures match the pbix
  under "Ambos".

## Streamlit app (`dashboards/streamlit/`)
8 pages: Menú · Glosario · Vista General · Performance · Evolución · Segmento de Mercado ·
Birth Rate · Informe Dinámico. `app.py` = nav + pages; `core.py` = data load, the period
windows/measures and Spanish formatting. Theme: ALL selection controls (top-nav active
page, radios, multiselect chips, focus states — via theme `primaryColor` + the CSS block)
use the menu navy `#002060`; the accent `#1467BC` remains only in chart palettes and KPI
card titles.
Run: `cd dashboards/streamlit && pip install -r requirements.txt && python -m streamlit run app.py`.
- **Deep links**: `?page=<nav name>` (e.g. `?page=Vista%20General`) opens that page directly.
- **Country filter**: a `st.segmented_control` on **its own row above** the 8-column
  filter bar (do NOT embed it as a 9th column: the control wraps onto two lines at
  ~1440 px viewports). Its labels are **mini-flag PNGs** (`streamlit/assets/flags/
  {es,pt}.png`, public domain from flagcdn) embedded as markdown data-URIs by
  `core._flag` (`core.PAISES`; ES+PT = None = ambos; alt text ES/PT if images fail).
  Flag emojis were rejected (don't render on Windows) and plain PNGs work everywhere.
  It feeds `apply_filters(..., pais=)`, so it filters
  numerator AND denominator: share with a country selected = share within that national
  market. Birth Rate plots one series per country (both when "Ambos"). "País" is also a
  breakdown field in `core.FIELDS`.
- **Period selection**: Año + Mes are **multi-select** (with a "Todos" option), defaulting to
  the latest period. `core.resolve(years, months, tipo)` returns `(cur, prev, has_prior, multi)`:
  a single (year, month) keeps the MES/L4M/YTD/TAM window model (compare vs the preceding
  block); multiple months/years sum the selection and compare vs the same months with the
  year(s) shifted back by the number of selected years (YoY). In multi mode the per-page
  MES/L4M/YTD/TAM selectors are hidden. `company_table`/`breakdown_table` take resolved
  `cur`/`prev` lists.
- **Vista General** increment charts depend only on the YEAR (not the month filter). The
  monthly chart shows two bars (this year vs prior year) for Ventas/Market Share; in **BPS**
  mode it shows a single per-month year-over-year BPS. Tooltips are typed by metric
  (`es_pct` / `es_escala` / `es_sig` for BPS, with adaptive decimals so a tiny BPS isn't 0).
  KPI cards have no hover tooltips (read by color + arrow).
- `core.window` returns an **empty** prev/ly window at the data boundary (no negative slicing).

## Evidence dashboard (`dashboards/evidence/`)
Same 8-page report in BI-as-code (SQL + Markdown). Built, run and verified locally; the
SvelteKit scaffolding (`package.json`, etc.) is committed (`npm install && npm run sources &&
npm run dev`). Period = Año + Mes `ButtonGroup`s; the window type is a third `ButtonGroup`;
measures + period windows are computed **in the page queries** (a `pidx` month index).
Every data page has a **country selector with mini-flag PNGs** — the custom component
**`components/PaisInput.svelte`** (auto-imported by Evidence from `components/`), because
the native ButtonGroup only takes plain-text labels. It writes `inputs.pais` (ALL/ES/PT)
via `getInputContext()` exactly like ButtonGroup; it reuses ButtonGroup's Tailwind class
strings verbatim (Tailwind does NOT scan `components/`, so only classes already compiled
into core-components work — use inline styles for anything else). The PNGs live in
`components/flags/` and Vite inlines them as data-URIs. Each query filters with
`and ('${inputs.pais}' = 'ALL' or f.country_code = '${inputs.pais}')` — remember to add it
to BOTH numerator and denominator CTEs of any new query. `fact_full` exposes
`country_code`/`country` (from DIM_COUNTRY); "País" (`country`) is also an option in the
field-selector dropdowns.
- **Number formatting is done in SQL** (DuckDB has no locale `format`): European/Spanish
  style (`1.234.567`, `19,6 %`) via `printf` + `replace`; adaptive scale `es_escala`
  (mill./mil/units) and adaptive-decimals BPS `es_sig` likewise. Tables expose `*_fmt`
  string columns and colored `*_html` delta columns (`<Column contentType=html />`) instead
  of `fmt=` + `contentType=delta`, to match the green▲/red▼/orange–/gray○ convention.
- **Vista General Top 7** uses a custom `echartsOptions` tooltip: absolute total colored by
  legend state + arrow & signed delta vs prior (per-row `crecimiento` looked up from the
  query rows inside the formatter).
- The Streamlit **year/month multi-select** was attempted (Dropdown `multiple=true` + a
  multi/single CTE) but **reverted** — it broke rendering; Evidence stays single-select
  `ButtonGroup`s. Remaining gaps + the multi-select handoff are in
  **`dashboards/evidence/PARITY_TODO.md`** (Streamlit is the reference).
- **Deploy = GitHub Pages**, via `.github/workflows/deploy-evidence.yml` (on push to `main`
  + manual `workflow_dispatch`). It runs `npm ci && npm run sources && npm run build` inside
  `dashboards/evidence`, uploads `build/` as a Pages artifact and deploys it. The Pages
  subpath (**base path**) is set in **`evidence.config.yaml` → `deployment.basePath:
  /iberia-marketshare`** — Evidence reads the base path **only** from there (it does *not*
  read a `BASE_PATH` env var; that was a prior bug → home loaded unstyled and every other
  page 404'd because `_app/…` assets and nav links pointed at the domain root instead of the
  `/iberia-marketshare/` subpath). The base path only prefixes internal links/assets; the
  site is always written to `build/`, **not** `build/<repo-name>/`. Because it lives in the
  config, **`npm run dev` also serves under `/iberia-marketshare/`** locally. Requires
  **Settings → Pages → Source = GitHub Actions**. Public URL:
  `https://isanagui1818.github.io/iberia-marketshare/`.
  Netlify/Vercel are alternatives (base dir `dashboards/evidence`, no base path needed);
  Evidence Cloud has no free tier.
- **Dependencies trimmed for security**: only the **DuckDB** datasource is kept; all unused
  connectors (BigQuery, Snowflake, Databricks, Postgres, MySQL, MSSQL, SQLite, Trino,
  MotherDuck, CSV, source-javascript) were removed from `package.json` + `evidence.config.yaml`
  (they pulled a big vulnerable tree → ~64% fewer npm advisories). `typescript` is pinned to
  `^5` in `overrides` (Evidence's `svelte2tsx` peer breaks on TS 6). Further `overrides`
  clear every fixable advisory: `echarts` 6.1 (the only runtime one — verified: build +
  charts + the custom Top 7 tooltip all work), `prismjs`, `cookie`, `esbuild`, `nanoid@4`,
  `minimatch@9`, `vitest`/`@vitest/coverage-v8` 3.2.6. Do NOT override `svelte` (Evidence
  pins svelte 4 as an exact peer — a `svelte@5` override breaks resolution). Residual
  advisories are only `svelte@4` / `vite@5` / `@sveltejs/kit` — locked by Evidence 40
  itself with no patched compatible release; npm's only "fix" is a breaking downgrade to
  evidence v29, so left as-is (build-time only, not in the published site).
  **Sandbox note**: `npm run sources` needs `extensions.duckdb.org` (DuckDB parquet wasm
  extension), which the agent network policy blocks — it works in CI/locally; `evidence build`
  itself completes here.

## Comparison convention (both dashboards)
green ▲ up vs prior period · red ▼ down · orange – no change · gray ○ no prior period.
**BPS returns 0** when there is no prior period (instead of an unreal value). Streamlit bars
show a 2-line hover tooltip (absolute total + variation vs prior); Evidence's tooltip is
limited by the chart component.

## Conventions / gotchas
- Streamlit: launch with `streamlit run` (not `python`); after editing code, **restart** the
  server (a browser refresh keeps the old module in memory). KPI/menu styling lives in the CSS
  block at the top of `app.py`; menu buttons use `st-key-mb_*` classes.
- Number format is European/Spanish (`68,9 mill.`, `19,6 %`) via `core.es_*`; `es_escala`
  picks mill./mil/units. Plotly charts use `separators=",."`.
- **Evidence gotchas**: a `ButtonGroup` value is read as `${inputs.name}` (not `.value`, that's
  for Dropdowns) and its default goes on a `ButtonGroupItem` (`defaultValue=`). Evidence does
  **not** expose a reactive (input-driven) query as a table to other queries, so the period
  CTE **and any `*_fmt`/`*_html` formatting columns are inlined** into the same query via an
  `agg` CTE — never `select … from <reactive_query>` (that throws `Catalog Error: Table …
  does not exist`). A numeric dropdown default needs `defaultValue={202412}` (not a string).
  For a custom ECharts tooltip/config, pass `echartsOptions={…}` (applied last via
  `setOption`), **not** `options={…}` (silently overwritten by Evidence's config build).
- **Cloud-synced repo**: this working copy is under a synced `Documents/` folder. The sync
  tool drops `+page (# Edit conflict … #).md` files into the generated `.evidence/template/`,
  which 500s the whole dev server (`Files prefixed with + are reserved`). Fix: delete any
  `*Edit conflict*` files under `dashboards/evidence/.evidence/` and restart `npm run dev`.
- The synthetic workbook (`data/synthetic/*.xlsx`) is gitignored; the CSVs in
  `dashboards/data/` are committed (synthetic → safe) so the apps deploy self-contained.
  Exception: `flat_fact_for_looker.csv` is derived data (~15 MB) and is NOT committed —
  regenerate it with `python dashboards/looker-studio/make_flat_fact.py`.
- When the dataset changes, re-export the CSVs, re-run
  `data/synthetic/add_country_split.py` (restores the country split) and
  `dashboards/looker-studio/make_flat_fact.py`, and keep `sql/04_gold_star_schema` in sync.
