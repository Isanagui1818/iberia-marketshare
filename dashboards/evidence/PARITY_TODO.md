# Evidence — parity with the Streamlit build (handoff checklist)

Goal: bring the Evidence dashboard to feature parity with `dashboards/streamlit/`.
**Streamlit is the reference implementation** — read `dashboards/streamlit/app.py` and
`core.py` and translate the logic to Evidence SQL/Markdown. The Evidence-specific gotchas are
in the repo `CLAUDE.md` ("Evidence gotchas"). Verify each item locally with `npm run dev`.

## Already done in Evidence

- 8 pages render; period framework MES/L4M/YTD/TAM via `pidx`; measures in page queries.
- Año + Mes `ButtonGroup`s (single select), default to the latest period.
- **Comparison colours (4 states)**: tables ship SQL-built `*_html` delta columns
  (green ▲ / red ▼ / orange – / gray) rendered with `contentType=html`; Top 7 bars
  4-colour split; **BPS = 0** when no prior (vg_kpis, seg_cat).
- **European format + adaptive scale in SQL**: `printf`+`replace` for `1.234.567` /
  `19,6 %`, `es_escala` (mill./mil/units) and adaptive-decimals BPS `es_sig`.
- **Increment charts depend only on the YEAR** (ignore the month input); the monthly
  chart in BPS mode shows the real per-month YoY BPS (single series).
- **Top 7 custom tooltip** via `echartsOptions` (absolute total colored by state +
  arrow & signed delta vs prior) — verified working on echarts 6.
- No clutter: no static bar labels, no redundant KPI hover tooltips.
- Monthly chart split columns (#002060 / #00ACED); sidebar order via `sidebar_position`.

## Pending — port from Streamlit

1. **Multi-select Año/Mes + "Todos"** (the big one). Mirror `core.resolve()`:
   - Make Año and Mes **multi-select** (Evidence `<Dropdown multiple=true>` with a select-all,
     or keep ButtonGroups + a "Todos" item). The period CTE must accept *lists* of years/months
     (use `where year in ${inputs.anios.value}` / `month_number in ${inputs.meses.value}`).
   - **Single (1 year + 1 month)** → keep the window model (MES/L4M/YTD/TAM vs preceding block).
   - **Multiple** → sum the selected periods (current) and compare vs the **same months with each
     selected year shifted back by the number of selected years** (May+Jun 2023 → May+Jun 2022;
     2022+2023 → 2020+2021), `has_prior=false` (→ gray, BPS 0) when that prior block has no data.
   - Hide the MES/L4M/YTD/TAM `ButtonGroup` in multi mode (Svelte `{#if}` on the input).
   - A previous attempt (Dropdown `multiple=true` + a multi/single CTE) **broke rendering
     and was reverted** — start from the gotchas in `CLAUDE.md` before retrying.

2. **Typed tooltips on the remaining charts** (% for Market Share, adaptive value for
   Ventas, es_sig for BPS). Evidence's default tooltip lists all series; a fully custom
   tooltip like the Top 7 one needs `echartsOptions` per chart or a raw `<ECharts>`
   component (optional, more fragile).

## Verify

`cd dashboards/evidence && npm install && npm run sources && npm run dev` → check every page
loads with data and no Catalog errors; test 2022-01 (no prior → gray, BPS 0) and a multi-select.
