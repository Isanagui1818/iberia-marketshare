> [!NOTE]
> _Published on **GitHub Pages** at
> <https://isanagui1818.github.io/iberia-marketshare/>, built and deployed automatically
> on every push to `main`. Also runs locally with the Evidence dev server._

# Evidence.dev dashboard

BI-as-code version of the report: SQL queries + Markdown render an interactive site.
Git-native and deployed free on **GitHub Pages** (Netlify/Vercel also work). It mirrors
the **8-page structure of the Streamlit build**, on the same synthetic star schema.

## Setup

The Evidence / SvelteKit scaffolding (`package.json`, `evidence.config.yaml`, …) is
committed, so a fresh clone runs with no extra steps:

```bash
cd dashboards/evidence
npm install          # Node 24 recommended (see note below)
npm run sources      # builds the DuckDB tables from ../data/*.csv
npm run dev          # open http://localhost:3000
```

`node_modules/` and the `.evidence/` build dir are gitignored.

> **Node/npm version:** `package-lock.json` is generated with **npm 11 (Node 24)**, which
> is also what CI builds with. `npm ci` under npm 10 (Node 20) re-resolves the
> range-keyed `overrides` differently and fails with a bogus "lock file out of sync".
>
> **Security:** `package.json` keeps only the DuckDB datasource (unused connectors were
> removed) and pins `overrides` for every fixable npm advisory (echarts 6, vitest 3.2.6,
> prismjs, cookie, esbuild, nanoid, minimatch…). The remaining flagged packages
> (`svelte@4` / `vite@5` / `@sveltejs/kit`) are pinned by Evidence itself with no patched
> compatible release — build-time only, not shipped in the published site.

## Pages (mirror of the Streamlit report)

| Page | File | What it shows |
|------|------|---------------|
| Portada | `pages/index.md` | Description, last loaded period, navigation. |
| Glosario | `pages/glosario.md` | Definitions of the measures and period windows. |
| Vista General | `pages/vista-general.md` | Company KPIs (Ventas, Market Share, %Crec., BPS), monthly evolution vs last year, market Top 7. |
| Performance | `pages/performance.md` | Full metric table by the selected dimension (field selector). |
| Evolución | `pages/evolucion.md` | Time series of the top-6 members of a dimension (Ventas / Market Share). |
| Segmento de Mercado | `pages/segmento.md` | Category comparison L4M / L3M with growth and BPS. |
| Birth Rate | `pages/birth-rate.md` | Context series (birth rate) + annual average. |
| Informe Dinámico | `pages/informe-dinamico.md` | Pivot builder by 1–2 dimensions, exportable to CSV. |

## How it's wired

- `sources/marketshare/connection.yaml` — in-memory DuckDB connection.
- `sources/marketshare/fact_full.sql` — star schema joined via `read_csv_auto` on the
  shared `../data/*.csv`; exposes a wide fact plus `pidx` (a continuous month index used by
  the period windows).
- `sources/marketshare/birth_rate.sql` — the context series with readable labels.
- The **period** is chosen with two `ButtonGroup`s (Año + Mes); the window type
  (MES / L4M / YTD / TAM) is a third `ButtonGroup`, defaulting to the most recent period.
- **Period comparisons match the Power BI report**
  ([`../../powerbi/powerbi_anonimizado.pbix`](../../powerbi/powerbi_anonimizado.pbix)):
  L3M / L4M vs the 3 / 4 months immediately before, YTD vs prior-year YTD, TAM vs the
  previous 12 months. MES is compared with the previous month in the KPIs and with the
  **same month last year** in the Vista General company table / Top 7 (the report's
  `... LY Switch` measures); Performance shows both (`Ventas -1` and `Ventas Mes LY`).
- The **measures** (Market Share = company / market sales in the window, BPS = Δ share ×
  10 000, %Peso) are computed **in the page queries**, since Evidence inputs only resolve at
  query time (not in sources). The period windows use a continuous month index `pidx`.
- **Comparison colors**: green = up vs prior period · red = down · orange = no change ·
  gray = no prior period to compare. **BPS returns 0** when there is no prior period
  (instead of an unreal value).
- **European/Spanish number format** (`1.234.567`, `19,6 %`) is produced **in SQL** with
  `printf` + `replace` (DuckDB has no locale-aware `format`): integers via
  `replace(printf('%,d', x), ',', '.')`, percentages via
  `replace(printf('%.1f', x*100), '.', ',') || ' %'`. The adaptive scale (`mill.`/`mil`/
  units, `es_escala`) and the adaptive-decimals BPS (`es_sig`) are computed the same way.
- **Colored delta columns** in the tables: each `pct_crec` / `crecimiento` / `bps` ships a
  sibling `_html` column built in SQL (`'<span style="color:#2E9E5B">▲ …</span>'`) and is
  rendered with `<Column contentType=html />` — this gives the arrow + value + color of the
  Streamlit/Power BI convention, which Evidence's built-in `contentType=delta` can't fully
  reproduce.
- **Typed tooltip on the Top 7 chart** (Vista General): the stacked horizontal `BarChart`
  passes a custom `echartsOptions={{ tooltip: { formatter } }}`. The formatter finds the
  active (non-zero) stack series, shows the absolute total colored by the legend state and,
  below it, the arrow + signed difference vs the prior period. The per-row `crecimiento` is
  looked up from the query rows inside the formatter (ECharts only receives the x/y columns
  in `params.data`).

> A `periods.sql` source is also included (distinct loaded periods) in case you prefer a
> period dropdown over the Año/Mes button groups.

> If `read_csv_auto('../data/...')` doesn't resolve in your Evidence version, copy the CSVs
> from `dashboards/data/` into `sources/marketshare/` and change the paths to local
> filenames (Evidence also auto-loads CSVs placed inside a source folder).

## Gotchas (worth knowing before editing the pages)

- **No query chaining off a reactive query.** Evidence won't expose an input-driven query
  as a table to another query (`from other_query` → `Catalog Error: Table … does not
  exist`). So the formatting columns (`*_fmt`, `*_html`) are **inlined into the same query**
  via an `agg` CTE — never a separate `select … from <reactive_query>`. The period CTE is
  inlined into every query for the same reason.
- **Custom ECharts config goes through `echartsOptions`, not `options`.** `<BarChart
  options={…}>` is overwritten by Evidence's own config build; `echartsOptions={…}` is
  applied last via `chart.setOption()` and survives. The Top 7 tooltip relies on this.
- **`ButtonGroup` vs `Dropdown` value.** A `ButtonGroup` value is read as `${inputs.name}`;
  a `Dropdown` value as `${inputs.name.value}`. Año/Mes/Ventana are single-select
  `ButtonGroup`s (the Streamlit multi-select is not ported here). A numeric dropdown default
  needs `defaultValue={2024}` (number, not a string).
- **Cloud-synced working copy.** This repo lives under a synced `Documents/` folder. The
  sync tool can drop `+page (# Edit conflict … #).md` files into the generated
  `.evidence/template/`, which crashes the dev server (`Files prefixed with + are
  reserved`). If the whole site 500s, delete any `*Edit conflict*` files under
  `dashboards/evidence/.evidence/` and restart `npm run dev`.

## Deploy (GitHub Pages)

The site is published automatically by the
[`deploy-evidence.yml`](../../.github/workflows/deploy-evidence.yml) GitHub Actions
workflow:

- **Live URL:** <https://isanagui1818.github.io/iberia-marketshare/>
- **Triggers:** every push to `main`, plus manual runs from the **Actions** tab
  (`workflow_dispatch`) to preview a branch before merging.
- **What it does:** runs `npm ci && npm run sources && npm run build` in
  `dashboards/evidence`, then uploads the build as a Pages artifact and deploys it. No
  secrets or external connections — the data is committed synthetic CSVs.
- **Base path:** the Pages subpath is set in `evidence.config.yaml` →
  `deployment.basePath: /iberia-marketshare`. Evidence reads it **only** from there (it does
  **not** read a `BASE_PATH` env var) and uses it to prefix every internal asset (`_app/…`)
  and page link so they resolve under the `/iberia-marketshare/` subpath. Because it lives in
  the config, `npm run dev` also serves under that subpath locally.

### One-time setup

In the GitHub repo: **Settings → Pages → Build and deployment → Source = GitHub Actions**.
After that, the workflow deploys on its own.

### Run / re-deploy manually

1. **Actions** tab → **Deploy Evidence dashboard to GitHub Pages** → **Run workflow**.
2. Or just push to `main`.

Watch the run with the GitHub CLI:

```bash
gh run list --workflow=deploy-evidence.yml
gh run watch        # follow the latest run
```

> **Alternatives:** Netlify/Vercel also work — set the base dir to `dashboards/evidence`,
> build command `npm run sources && npm run build`, publish dir `build`. When served from a
> domain root, clear `deployment.basePath` in `evidence.config.yaml` (no subpath needed).
