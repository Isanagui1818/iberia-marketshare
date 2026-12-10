# Power BI — Model notes

## Ready-made report: `powerbi_anonimizado.pbix`

The finished report is committed: **[`powerbi_anonimizado.pbix`](powerbi_anonimizado.pbix)**.
Open it with Power BI Desktop — no setup needed.

- **11 pages**, as in the original design: Menú · Glosario · Vista General · Performance ·
  Evolución · Evolución barras · L4M / L3M Segmento de Mercado · Birth Rate · Informe
  Dinámico, plus the L4M / L3M help tooltips. Same visuals, bookmarks (filter panels),
  slicers and cross-filter interactions as the original; every name, logo and value of the
  real project was replaced by the synthetic ones.
- **Data source**: the committed CSVs in [`../data/`](../data/), read
  over HTTPS from the public GitHub repo. The path is the Power Query parameter
  **`RutaDatos`** (*Transformar datos → Administrar parámetros*); point it to any other copy
  of the CSV folder (e.g. a fork) if needed. The data is already embedded, so the report
  opens offline; **Inicio → Actualizar** reloads it. If Power BI asks for credentials for
  `raw.githubusercontent.com`, choose **Anónimo**. If it asks for **privacy levels**, give
  every `https://raw.githubusercontent.com/` row the **same** level (**Público** fits: the
  CSVs are public; **Privado** also works). These settings are stored on each user's
  machine, not in the `.pbix`.
- **Period selectors** list the windows from shortest to longest — MES · L4M (L3M) · YTD ·
  TAM — via the hidden `_AuxPeriod[Period Order]` sort column. `Selected Period ID`
  (TAM = 1 … MES = 4) is unchanged and still drives the `... Switch` measures.
- **Country**: the report shows the Iberian total (ES + PT). `FACT_TABLE[Country ID]` is
  loaded but there is no `DIM_COUNTRY` filter, unlike the Streamlit/Evidence apps, where
  "both flags" gives exactly the Power BI figures.
- **Calendar**: `Current Year` / `Current Month` ("Año Actual" / "Mes Actual") are derived
  from the last period of `DIM_CALENDAR`, so the default selection follows the data.

### Period comparisons (as defined with the business)

| Window | Compared with |
|---|---|
| **MES** | previous month (`Mes-1`) **and** same month last year (`Mes LY`). The Vista General **BPS card** (`BPS Mes`) compares with the **previous month**; the Vista General period chart and company table, and Segmento de Mercado, use **Mes LY**. |
| **L3M** | the 3 months immediately before (e.g. Aug–Oct 2025 vs May–Jul 2025) |
| **L4M** | the 4 months immediately before |
| **YTD** | same YTD period of the previous year |
| **TAM** | the previous 12 months |

The Streamlit and Evidence apps implement the same windows; their figures match the
report (checked on `Compañía SN`, `Valor €`, 07/2026).

The rest of this file is the guide to **rebuild** the model from scratch.

## 1. Load

Power BI Desktop → **Get Data → Excel** → import the 9 data tables:
`FACT_TABLE`, `DIM_CALENDAR`, `DIM_PROD`, `DIM_CHANNEL`, `DIM_SALES_TYPE`, `DIM_UNITS`,
`DIM_CATEGORY`, `DIM_SOURCE`, `DIM_COUNTRY`. The helper/parameter tables are **not** imported — they are
created as DAX (see [`dax/`](dax/)).

## 2. Relationships (star schema)

| From (FACT_TABLE) | To | Cardinality |
|---|---|---|
| `Period ID`      | `DIM_CALENDAR[Period ID]`     | many-to-one |
| `Product ID`     | `DIM_PROD[Product ID]`        | many-to-one |
| `Channel ID`     | `DIM_CHANNEL[Channel ID]`     | many-to-one |
| `Sales Type ID`  | `DIM_SALES_TYPE[Sales Type ID]` | many-to-one |
| `KPI Flag ID`    | `DIM_UNITS[KPI Flag ID]`      | many-to-one |
| `Category ID`    | `DIM_CATEGORY[Category ID]`   | many-to-one |
| `Country ID`     | `DIM_COUNTRY[Country ID]`     | many-to-one |
| `DIM_CATEGORY[Source ID]` | `DIM_SOURCE[Source ID]` | many-to-one (snowflake) |

> Do **not** also relate `DIM_PROD[Category ID] → DIM_CATEGORY`: it would create a
> second path FACT→DIM_CATEGORY and an ambiguous filter. Category is filtered directly
> from the fact. `_AuxPeriod` stays **disconnected**. The field-parameter tables are linked to
> `_AuxKPIs[Selected KPI ID]` on purpose (both directions): the report's KPI slicers filter
> through it.
>
> `DIM_COUNTRY` is **not** imported in the `.pbix` yet, so `FACT_TABLE[Country ID]` has no
> relationship. The Streamlit and Evidence apps do use it.

## 3. Date table

Mark `DIM_CALENDAR` as date table (**Table tools → Mark as date table**, column `Date`).
Turn **Auto date/time off** (*File → Options and settings → Options → Data load → Time
intelligence*): the report does not use the auto-generated `LocalDateTable` tables, and
they were removed from the `.pbix`.
Grain is monthly (each row = first day of month), so the month/year time-intelligence in
the measures works.

## 4. DAX (measures, field parameters, helper table)

Don't rewrite anything — paste from [`dax/`](dax/) in this order:

1. `dax/01_calculated_tables.dax` → `_AuxPeriod` (period-type selector).
2. Create an empty table `Measure`, then `dax/03_measures.dax` → the 86 measures.
3. `dax/02_field_parameters.dax` → the 6 field parameters (create via *New parameter →
   Fields*, then paste the block).

See [`dax/README.md`](dax/README.md) for the dependency order and a bulk-import shortcut.

## 5. The dynamic framework (how it fits together)

- **`_AuxPeriod`** slicer picks the period type (MES / L4M / YTD / TAM). Every
  `...Período Switch` measure reads `SUM(_AuxPeriod[Selected Period ID])` to return the
  matching variant — so one slicer reshapes every KPI from month to YTD to MAT.
- **`ParameterField`** (field parameter over *columns*) swaps the breakdown axis
  (Manufacturer, Category, Brand, Channel, Format…). The `Ventas Globales … Switch`
  measures `REMOVEFILTERS` the selected level to compute the "total" denominator for
  **%Peso**.
- **`ParameterKPIs` / `ParameterMarket Año|Período (+ -1)`** (field parameters over
  *measures*) let a single visual show Ventas / Market Share / BPS / Crecimiento and their
  current vs `-1` / `LY` comparisons.
- **Market Share** = share within `DIM_PROD[Manufacturer]`; **BPS** = share delta ×10 000.

## 6. Build the report

KPI cards and a trend over `DIM_CALENDAR`, a ranking bar on the `ParameterField` axis with
the `ParameterMarket Período` measure parameter, slicers for `_AuxPeriod`, the "Métrica"
field (Volumen Kg / Valor € / Unidades / Volumen L) and Channel. Export key views to
`dashboards/powerbi/screenshots/` for the README.

## 7. Territorio (España: Comunidad Autónoma > Provincia)

Página territorial en [`territorial/`](territorial/): tablas `FACT_TERRITORIAL` y `DIM_TERRITORIO`
(CSV versionados), consultas Power Query, medidas `dax/04_territorial.dax` y la estructura de la
página. Pasos y relaciones en [`territorial/README.md`](territorial/README.md). El `.pbix` del
informe no incluye esta página hasta que se monte en Power BI Desktop.
