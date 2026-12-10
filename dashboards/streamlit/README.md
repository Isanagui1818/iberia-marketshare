> [!NOTE]
> _This is a preliminary version that will keep being improved. The structure is already complete, but aesthetic improvements are still pending._

# Streamlit dashboard — Market Data SN

Multi-page Python replica of the Power BI report, in Spanish, on the synthetic data.
A code-native version of the original 8-page report.

**Live app — [📊iberia-marketshare.streamlit.app](https://iberia-marketshare.streamlit.app/)** ·
published and ready to consult, no setup required. The [Run locally](#run-locally) section
below is only needed to launch it on your own machine.

## Pages

`Menú` (landing + nav) · `Glosario` · `Vista General` (KPIs, increment vs prior period,
market performance + Top 7) · `Performance` (field/KPI selectors, full metrics table) ·
`Evolución` (line/bar over time) · `Segmento de Mercado` (product comparison, L4M/L3M) ·
`Birth Rate` · `Informe Dinámico` (build + export to CSV/Excel).

## Files

- `app.py` — navigation (tab-style top nav), shared filter bar, the 8 page renderers.
- `core.py` — data load, the period framework (MES/L4M/YTD/TAM + `-1`/LY, with empty
  windows at the data boundary), the measures (Ventas, Market Share, BPS, %Peso, growth),
  the comparison colors/arrows and European number formatting.
- `.streamlit/config.toml` — theme matching the report: all selection controls (nav,
  radios, multiselect chips, focus) use the menu navy `#002060`; the lighter accent
  `#1467BC` remains in chart palettes and KPI card titles.

**Period selection** — Año and Mes are multi-select (with "Todos"): a single year+month uses
the MES/L4M/YTD/TAM window model; selecting several months/years sums them and compares
against the same period of the prior year(s) (`core.resolve`).

**Period comparisons — same as the Power BI report** (`core.prev_window`): L3M / L4M vs
the 3 / 4 months immediately before, YTD vs prior-year YTD, TAM vs the previous 12 months.
MES is compared with the **same month last year** in Vista General (period chart and
company table + Top 7), as the report's `... LY Switch` measures do; the BPS card shows
`BPS Mes` (vs previous month), `BPS YTD` and `BPS TAM`, and Performance adds the `MES LY`
columns next to `MES-1`. With both country flags selected the figures equal the report's.

**Deep links** — `?page=<name>` opens a page directly, e.g.
[`?page=Vista%20General`](https://iberia-marketshare.streamlit.app/?page=Vista%20General).

**Comparison convention** (charts, tables, KPIs): green ▲ up vs prior period · red ▼ down ·
orange – no change · gray ○ no prior period to compare. **BPS returns 0** when there is no
prior period. Bars show a 2-line hover tooltip: absolute total + variation vs the prior
period.

## Run locally

```bash
cd dashboards/streamlit
pip install -r requirements.txt
python -m streamlit run app.py        # opens http://localhost:8501
```

> Reads `../data/*.csv`. The dataset now has ~19 anonymized companies (`Compañía SN` is the
> focal one) so the "Top 7" makes sense. The Power BI report
> ([`../powerbi/powerbi_anonimizado.pbix`](../powerbi/powerbi_anonimizado.pbix)) reads
> these same CSVs, so both always show the same data.

## Fidelity note

Structure, colors, the dynamic selectors and all the measures are replicated. Streamlit is
not pixel-perfect vs Power BI (different engine); a few native-visual details are
approximated, not cloned.

## Despliegue (Streamlit Community Cloud)

La app se publica sin servidor propio, leyendo el repo de GitHub:

1. En [share.streamlit.io](https://share.streamlit.io) → **Create app** → repositorio
   `Isanagui1818/iberia-marketshare`, rama `main`.
2. **Main file path**: `dashboards/streamlit/app.py` (las dependencias se leen de
   `dashboards/streamlit/requirements.txt`, y los datos de `dashboards/data/` por ruta relativa).
3. Desplegar. Las actualizaciones de `main` se aplican al reiniciar la app.

Los datos se cargan con `core.load()`, que omite las tablas territoriales (no las usa esta app).
