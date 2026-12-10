# Dashboard data

The synthetic star schema exported from `../../data/synthetic/marketshare_synthetic.xlsx`
to CSV, so the dashboards are self-contained and deployable. **All synthetic/anonymized** —
safe to commit (unlike the source workbook, these are tracked on purpose).

- `DIM_*.csv`, `FACT_TABLE.csv`, `FACT_BIRTH_RATE.csv` — the model tables (one per file).
- **Country split**: `DIM_COUNTRY.csv` (ES España / PT Portugal) + a `Country ID` FK on
  both facts. Spain holds ~70 % of the market value and Portugal ~30 %; the assignment is
  deterministic per product×channel×sales-type×pack combo (never per period/measure), so
  the "Ambos" view equals the pre-split model exactly. Generated/refreshed with
  `python ../../data/synthetic/add_country_split.py`.
- `flat_fact_for_looker.csv` — the fact denormalized into one wide table (for Looker Studio,
  which prefers a single source). **Not committed** (~15 MB of derived data): generate it
  locally with `python ../looker-studio/make_flat_fact.py` whenever you need it.

Regenerate the model tables by re-running the export step after changing the workbook,
then re-run `make_flat_fact.py`.

- **Territorio (España)**: `DIM_TERRITORIO.csv` (52 provincias con su Comunidad Autónoma) y
  `FACT_TERRITORIAL.csv` (Período × Producto × Territorio × KPI, solo España). Su suma por
  provincia cuadra con el total de España de `FACT_TABLE`. Generados con
  `python ../../data/synthetic/add_territory.py`. Ver `../powerbi/territorial/README.md`.
