# Nivel territorial de España (Comunidad Autónoma > Provincia)

Añade la página **Territorio** al modelo: los mismos datos sintéticos de España, repartidos
entre las 19 comunidades/ciudades autónomas y las 52 provincias, para poder filtrar y
comparar la cuota de mercado por región.

## Datos (ya generados y versionados)

| Archivo | Filas | Contenido |
|---|---|---|
| [`../../data/DIM_TERRITORIO.csv`](../../data/DIM_TERRITORIO.csv) | 52 | `Territory ID` (código INE de la provincia), `Provincia`, `CCAA ID`, `Comunidad Autónoma` |
| [`../../data/FACT_TERRITORIAL.csv`](../../data/FACT_TERRITORIAL.csv) | 940.368 | `Period ID`, `Product ID`, `Territory ID`, `KPI Flag ID`, `KPI Value` |

Generados por [`../../../data/synthetic/add_territory.py`](../../../data/synthetic/add_territory.py)
(determinista: volver a ejecutarlo da el mismo resultado).

- **Reconciliación**: para cada período, producto y KPI, la suma de las 52 provincias es
  exactamente el total de España de `FACT_TABLE` (`Country ID = 1`), sumando canal y
  sales type. Por eso el nivel territorial no contradice al resto del informe.
- **Reparto**: cada total nacional se reparte con un peso aproximado de población
  provincial, con un perfil propio de cada producto por provincia (sigma 0,15) y una pequeña
  variación mensual. Los pesos de población son aproximados y solo sirven para el reparto
  sintético; no son datos oficiales.
- **Solo España**: Portugal no tiene territorio.
- **Tamaño**: `FACT_TERRITORIAL.csv` pesa ~20 MB. Se versiona porque el informe lee los CSV de GitHub raw.

## Modelo: relaciones

| Desde | Hasta | Cardinalidad |
|---|---|---|
| `FACT_TERRITORIAL[Period ID]` | `DIM_CALENDAR[Period ID]` | muchos a uno |
| `FACT_TERRITORIAL[Product ID]` | `DIM_PROD[Product ID]` | muchos a uno |
| `FACT_TERRITORIAL[KPI Flag ID]` | `DIM_UNITS[KPI Flag ID]` | muchos a uno |
| `FACT_TERRITORIAL[Territory ID]` | `DIM_TERRITORIO[Territory ID]` | muchos a uno |

La jerarquía **Territorio** en `DIM_TERRITORIO` es `Comunidad Autónoma > Provincia`. El filtro por
CCAA se propaga a las provincias por la relación `Territory ID`; no hace falta una relación con `CCAA ID`.

## Cargar los datos (Power BI Desktop)

1. **Inicio → Transformar datos → Nueva consulta en blanco** (dos veces). Pega cada bloque de
   [`territorial_power_query.pq`](territorial_power_query.pq) en su consulta y dale el nombre de su
   bloque: `FACT_TERRITORIAL` y `DIM_TERRITORIO`.
2. **Cerrar y aplicar**. Power BI crea las relaciones de arriba (o créalas en la vista de modelo).
3. Pega las medidas de [`../dax/04_territorial.dax`](../dax/04_territorial.dax) en la tabla
   `Measure` (**Nueva medida**). Usan `DIM_CALENDAR[Date]`, que debe estar marcada como tabla de fechas.

## Estructura de la página "Territorio" (1280 × 720)

Copia de la estructura de la página territorial del informe original, con los nombres anonimizados:

- **Barra superior**: navegador de páginas (como las demás páginas) y encabezado del informe.
- **Fila de filtros 1** (y ≈ 65 px, altura 43): Año · Mes (ambos con su "actual") · KPI Flag ·
  Compañía · Área de negocio · Categoría / Subcategoría · **Comunidad Autónoma** · **Provincia**.
- **Selectores de período**: período (MES · L4M · YTD · TAM, sobre `_AuxPeriod`) y compañía focal.
- **Filtros de producto** (3 filas de segmentaciones, altura 80): Marca · Sub Marca · Producto ·
  Etapa · Mercado · Formato · Pack.
- **Tabla dinámica** (1246 × 415, posición 17, 234): filas = jerarquía `Comunidad Autónoma > Provincia`;
  valores = `Peso % Territorio`, `MS% Territorio`, `BPS Territorio` (y ventas) por cada período.
- **Cabeceras de grupo** de columnas (MES · L4M · YTD) encima de la tabla.
- **Botones de navegación** (atrás/adelante) abajo a la derecha.

## Pendiente / limitaciones

- No he podido editar el `.pbix` (su modelo está en formato binario comprimido), así que la
  página hay que montarla en Power BI Desktop siguiendo los pasos de arriba.
- Las medidas territoriales no se han probado en Power BI Desktop todavía; revisa que la cuota de
  una compañía sea coherente en un territorio concreto (por ejemplo Madrid) antes de publicar.
- Los datos se subirían a GitHub para que el `.pbix` los lea: confirma antes de hacer commit/push.
