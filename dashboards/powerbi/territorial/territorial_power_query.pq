// ============================================================================
// Power Query · Nivel territorial (España). Crear dos consultas en blanco en
// Power BI Desktop (Obtener datos → Consulta en blanco → Editor avanzado) y
// pegar cada bloque en su consulta. Nombre de la consulta = nombre del bloque.
//
// Usa la misma carpeta de datos que el informe: la ruta de GitHub raw del
// parámetro RutaDatos (la misma que las consultas existentes). Si cambias la
// ruta de RutaDatos, cambia también la base de RUTA aquí.
// ============================================================================

// ---- Consulta: FACT_TERRITORIAL --------------------------------------------
let
    RUTA = "https://raw.githubusercontent.com/Isanagui1818/iberia-marketshare/main/dashboards/data/",
    Origen = Csv.Document(
        Web.Contents(RUTA & "FACT_TERRITORIAL.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Promovido = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    Tipado = Table.TransformColumnTypes(
        Promovido,
        {
            {"Period ID", Int64.Type},
            {"Product ID", Int64.Type},
            {"Territory ID", Int64.Type},
            {"KPI Flag ID", Int64.Type},
            {"KPI Value", type number}
        }
    )
in
    Tipado

// ---- Consulta: DIM_TERRITORIO ----------------------------------------------
let
    RUTA = "https://raw.githubusercontent.com/Isanagui1818/iberia-marketshare/main/dashboards/data/",
    Origen = Csv.Document(
        Web.Contents(RUTA & "DIM_TERRITORIO.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Promovido = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    Tipado = Table.TransformColumnTypes(
        Promovido,
        {
            {"Territory ID", Int64.Type},
            {"Provincia", type text},
            {"CCAA ID", Int64.Type},
            {"Comunidad Autónoma", type text}
        }
    )
in
    Tipado
