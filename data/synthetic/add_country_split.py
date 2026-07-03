"""Añade la dimensión de país (España / Portugal) al esquema en estrella.

Reparte el mercado ~70 % ES / ~30 % PT **por valor (Valor €)**, de forma
determinista y reproducible:

- El país se asigna por combinación `Producto × Canal × Sales Type × Pack`
  (nunca por período ni por métrica), como en la realidad: cada combinación
  la mide el panel de su país. Así todos los KPI flags y todos los meses de
  una misma combinación caen en el mismo país, la vista "Ambos" suma exactamente
  lo mismo que el modelo original y los 4 casos naranja de demo (meses que
  repiten el mes anterior) se conservan también dentro de cada país.
- La asignación se **estratifica por compañía**: las combinaciones de cada
  fabricante se recorren en orden md5 (estable) y se asignan a ES hasta cubrir
  ~70 % del valor de esa compañía; el resto a PT. Toda compañía con 2+
  combinaciones está presente en ambos países.
- `FACT_BIRTH_RATE` pasa a tener dos series: ES (la serie original) y PT
  (derivada de la ES con un desfase suave y ruido con semilla fija).

Idempotente: si los CSV ya tienen país, se reasigna desde cero (mismo resultado).
Actualiza también el workbook local (gitignorado) si existe.

    python data/synthetic/add_country_split.py
"""
from hashlib import md5
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "dashboards" / "data"
XLSX = Path(__file__).resolve().parent / "marketshare_synthetic.xlsx"

ES, PT = 1, 2
ES_TARGET = 0.70          # cuota objetivo de España sobre el valor (Valor €)
COMBO = ["Product ID", "Channel ID", "Sales Type ID", "Product Pack"]

DIM_COUNTRY = pd.DataFrame({
    "Country ID": [ES, PT],
    "Country Code": ["ES", "PT"],
    "Country Name": ["España", "Portugal"],
    "Flag": ["🇪🇸", "🇵🇹"],
})


def assign_countries(fact: pd.DataFrame, prod: pd.DataFrame) -> pd.DataFrame:
    """Mapa combinación -> Country ID (greedy 70/30 por valor, por compañía)."""
    # peso de cada combinación = su Valor € total (todas las métricas comparten país)
    w = (fact[fact["KPI Flag ID"] == 2]
         .groupby(COMBO)["KPI Value"].sum().rename("valor").reset_index()
         .merge(prod[["Product ID", "Manufacturer"]], on="Product ID", how="left"))
    w["h"] = [md5("|".join(map(str, k)).encode()).hexdigest()
              for k in w[COMBO].itertuples(index=False)]
    out = []
    for _, g in w.sort_values("h").groupby("Manufacturer"):
        target = g["valor"].sum() * ES_TARGET
        acc = 0.0
        for row in g.itertuples():
            country = ES if acc < target else PT
            acc += row.valor
            out.append((*[getattr(row, f"_{i+1}") for i in range(len(COMBO))], country))
    return pd.DataFrame(out, columns=COMBO + ["Country ID"])


def build_birth_rate(birth: pd.DataFrame) -> pd.DataFrame:
    """Serie ES = la original; serie PT derivada (nivel menor + estacionalidad propia)."""
    es = birth.drop(columns=["Country ID"], errors="ignore").copy()
    es["Country ID"] = ES
    rng = np.random.default_rng(42)
    t = np.arange(len(es))
    pt = es.copy()
    pt["Country ID"] = PT
    pt["KPI Value"] = (es["KPI Value"].to_numpy()
                       - 0.55                                   # PT parte de un nivel menor
                       + 0.18 * np.sin(2 * np.pi * t / 12 + 1.3)  # estacionalidad desfasada
                       + rng.normal(0, 0.05, len(es))).round(3)
    return pd.concat([es, pt], ignore_index=True)


def main():
    fact = pd.read_csv(DATA / "FACT_TABLE.csv").drop(columns=["Country ID"], errors="ignore")
    prod = pd.read_csv(DATA / "DIM_PROD.csv")
    birth = pd.read_csv(DATA / "FACT_BIRTH_RATE.csv")
    if "Country ID" in birth.columns:   # idempotencia: reconstruir desde la serie ES
        birth = birth[birth["Country ID"] == ES].drop(columns=["Country ID"])

    cmap = assign_countries(fact, prod)
    fact = fact.merge(cmap, on=COMBO, how="left")
    assert fact["Country ID"].notna().all(), "combinaciones sin país asignado"
    fact = fact[["Period ID", "Product ID", "Channel ID", "Sales Type ID",
                 "KPI Flag ID", "Category ID", "Country ID", "Product Pack", "KPI Value"]]
    birth2 = build_birth_rate(birth)[["Year", "Month Short", "KPI Value",
                                      "Period ID", "Country ID"]]

    DIM_COUNTRY.to_csv(DATA / "DIM_COUNTRY.csv", index=False, encoding="utf-8")
    fact.to_csv(DATA / "FACT_TABLE.csv", index=False)
    birth2.to_csv(DATA / "FACT_BIRTH_RATE.csv", index=False)

    # mantener el workbook local (gitignorado) alineado con los CSV exportados
    if XLSX.exists():
        sheets = pd.read_excel(XLSX, sheet_name=None)
        sheets["FACT_TABLE"] = fact
        sheets["FACT_BIRTH_RATE"] = birth2
        sheets["DIM_COUNTRY"] = DIM_COUNTRY
        with pd.ExcelWriter(XLSX, engine="openpyxl") as xw:
            for name, df in sheets.items():
                df.to_excel(xw, sheet_name=name, index=False)

    # ------------------------------ validación ------------------------------
    val = fact[fact["KPI Flag ID"] == 2]
    share_val = val.groupby("Country ID")["KPI Value"].sum() / val["KPI Value"].sum()
    share_rows = fact["Country ID"].value_counts(normalize=True)
    both = (fact.merge(prod[["Product ID", "Manufacturer"]], on="Product ID")
            .groupby("Manufacturer")["Country ID"].nunique())
    print(f"Valor €  -> ES {share_val[ES]:.1%} · PT {share_val[PT]:.1%}")
    print(f"Filas    -> ES {share_rows[ES]:.1%} · PT {share_rows[PT]:.1%}")
    print(f"Compañías en ambos países: {(both == 2).sum()}/{len(both)}")
    print(f"FACT_TABLE {len(fact):,} filas · FACT_BIRTH_RATE {len(birth2):,} filas")


if __name__ == "__main__":
    main()
