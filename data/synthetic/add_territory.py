"""Añade el nivel territorial de España (Comunidad Autónoma > Provincia) al esquema.

Genera dos tablas sintéticas a partir de FACT_TABLE (solo España, Country ID = 1):

- DIM_TERRITORIO.csv: 52 territorios = 50 provincias + Ceuta + Melilla, con su
  Comunidad Autónoma (19 CCAA incluidas las ciudades autónomas). Nombres y códigos
  INE, que son información pública.
- FACT_TERRITORIAL.csv: Período × Producto × Territorio × KPI Flag -> KPI Value.

Reparto, determinista y reproducible:

- Cada total nacional (Período, Producto, KPI Flag) de España se reparte entre las
  52 provincias. El peso de cada provincia es una población aproximada (solo como
  peso de reparto sintético, no es un dato oficial) multiplicada por una desviación
  fija de cada producto×provincia (lognormal, sigma 0,15) y una pequeña variación
  por período (sigma 0,02). Así cada producto tiene su propio perfil geográfico.
- Un mismo reparto por (Período, Producto) vale para los 4 KPI: el ratio
  Kg/€/Uds/L de cada provincia coincide con el nacional.
- Los valores se redondean a 2 decimales y el resto de redondeo se asigna al
  territorio con más peso, así que la suma territorial cuadra con el total de
  España (tolerancia 0,005).
- Se agregan Canal y Sales Type (el dashboard territorial no los segmenta y el total
  del Power BI ya los suma). Solo España: no hay territorio para Portugal.

Idempotente: con el mismo FACT_TABLE da siempre el mismo resultado.

    python data/synthetic/add_territory.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "dashboards" / "data"
ES = 1
SEED = 2026
SIGMA_PRODUCT = 0.15   # perfil geográfico propio de cada producto×provincia
SIGMA_PERIOD = 0.02    # variación mensual leve del reparto
KEYS = ["Period ID", "Product ID", "KPI Flag ID"]
GRUPO = ["Period ID", "Product ID"]

# (Territory ID = código INE de la provincia, Provincia, CCAA ID, Comunidad Autónoma,
#  peso de reparto aprox. en miles de habitantes)
PROVINCIAS = [
    (1, "Araba/Álava", 16, "País Vasco", 340),
    (2, "Albacete", 8, "Castilla-La Mancha", 390),
    (3, "Alicante/Alacant", 10, "Comunitat Valenciana", 1890),
    (4, "Almería", 1, "Andalucía", 730),
    (5, "Ávila", 7, "Castilla y León", 160),
    (6, "Badajoz", 11, "Extremadura", 670),
    (7, "Illes Balears", 4, "Illes Balears", 1240),
    (8, "Barcelona", 9, "Cataluña", 5900),
    (9, "Burgos", 7, "Castilla y León", 360),
    (10, "Cáceres", 11, "Extremadura", 400),
    (11, "Cádiz", 1, "Andalucía", 1240),
    (12, "Castellón/Castelló", 10, "Comunitat Valenciana", 610),
    (13, "Ciudad Real", 8, "Castilla-La Mancha", 500),
    (14, "Córdoba", 1, "Andalucía", 790),
    (15, "A Coruña", 12, "Galicia", 1120),
    (16, "Cuenca", 8, "Castilla-La Mancha", 190),
    (17, "Girona", 9, "Cataluña", 800),
    (18, "Granada", 1, "Andalucía", 920),
    (19, "Guadalajara", 8, "Castilla-La Mancha", 280),
    (20, "Gipuzkoa", 16, "País Vasco", 730),
    (21, "Huelva", 1, "Andalucía", 530),
    (22, "Huesca", 2, "Aragón", 230),
    (23, "Jaén", 1, "Andalucía", 620),
    (24, "León", 7, "Castilla y León", 450),
    (25, "Lleida", 9, "Cataluña", 440),
    (26, "La Rioja", 17, "La Rioja", 330),
    (27, "Lugo", 12, "Galicia", 325),
    (28, "Madrid", 13, "Comunidad de Madrid", 6900),
    (29, "Málaga", 1, "Andalucía", 1720),
    (30, "Murcia", 14, "Región de Murcia", 1530),
    (31, "Navarra", 15, "Comunidad Foral de Navarra", 680),
    (32, "Ourense", 12, "Galicia", 305),
    (33, "Asturias", 3, "Principado de Asturias", 1000),
    (34, "Palencia", 7, "Castilla y León", 160),
    (35, "Las Palmas", 5, "Canarias", 1150),
    (36, "Pontevedra", 12, "Galicia", 930),
    (37, "Salamanca", 7, "Castilla y León", 330),
    (38, "Santa Cruz de Tenerife", 5, "Canarias", 1120),
    (39, "Cantabria", 6, "Cantabria", 590),
    (40, "Segovia", 7, "Castilla y León", 160),
    (41, "Sevilla", 1, "Andalucía", 1950),
    (42, "Soria", 7, "Castilla y León", 90),
    (43, "Tarragona", 9, "Cataluña", 890),
    (44, "Teruel", 2, "Aragón", 135),
    (45, "Toledo", 8, "Castilla-La Mancha", 710),
    (46, "Valencia/València", 10, "Comunitat Valenciana", 2650),
    (47, "Valladolid", 7, "Castilla y León", 530),
    (48, "Bizkaia", 16, "País Vasco", 1160),
    (49, "Zamora", 7, "Castilla y León", 170),
    (50, "Zaragoza", 2, "Aragón", 1000),
    (51, "Ceuta", 18, "Ciudad Autónoma de Ceuta", 85),
    (52, "Melilla", 19, "Ciudad Autónoma de Melilla", 85),
]


def reparto_share(periods: np.ndarray, products: np.ndarray, peso: np.ndarray) -> np.ndarray:
    """Share (período, producto, territorio) que suma 1 sobre territorios."""
    rng = np.random.default_rng(SEED)
    tilt = np.exp(rng.normal(0, SIGMA_PRODUCT, (len(products), len(peso))))
    noise = np.exp(rng.normal(0, SIGMA_PERIOD, (len(periods), len(products), len(peso))))
    w = peso[None, None, :] * tilt[None, :, :] * noise
    return w / w.sum(axis=2, keepdims=True)


def main():
    fact = pd.read_csv(DATA / "FACT_TABLE.csv")
    es = fact[fact["Country ID"] == ES]
    totales = es.groupby(KEYS, as_index=False)["KPI Value"].sum()

    dim = pd.DataFrame(PROVINCIAS, columns=["Territory ID", "Provincia", "CCAA ID",
                                             "Comunidad Autónoma", "_peso"])
    peso = dim["_peso"].to_numpy(dtype=float)
    periods = np.sort(totales["Period ID"].unique())
    products = np.sort(totales["Product ID"].unique())
    share = reparto_share(periods, products, peso)

    # filas (Período, Producto, Territorio) con su share
    pe, pr, te = np.meshgrid(np.arange(len(periods)), np.arange(len(products)),
                             np.arange(len(peso)), indexing="ij")
    grid = pd.DataFrame({
        "Period ID": periods[pe.ravel()],
        "Product ID": products[pr.ravel()],
        "Territory ID": dim["Territory ID"].to_numpy()[te.ravel()],
        "_share": share.ravel(),
    })

    out = totales.merge(grid, on=GRUPO, how="left")
    out["KPI Value"] = (out["KPI Value"] * out["_share"]).round(2)

    # resto de redondeo: al territorio con más peso de cada (Período, Producto, KPI)
    ref = totales.set_index(KEYS)["KPI Value"]
    dif = (ref - out.groupby(KEYS)["KPI Value"].sum()).round(2)
    top = out.loc[out.groupby(KEYS)["_share"].idxmax()]
    key = pd.MultiIndex.from_frame(top[KEYS])
    out.loc[top.index, "KPI Value"] = (top["KPI Value"].to_numpy()
                                       + dif.reindex(key).to_numpy()).round(2)

    out = (out[["Period ID", "Product ID", "Territory ID", "KPI Flag ID", "KPI Value"]]
           .sort_values(["Period ID", "Product ID", "Territory ID", "KPI Flag ID"])
           .reset_index(drop=True))

    dim_out = dim.drop(columns=["_peso"])
    dim_out.to_csv(DATA / "DIM_TERRITORIO.csv", index=False, encoding="utf-8")
    out.to_csv(DATA / "FACT_TERRITORIAL.csv", index=False)

    # ------------------------------ validación ------------------------------
    chk = out.groupby(KEYS)["KPI Value"].sum()
    maxdiff = (chk - ref.reindex(chk.index)).abs().max()
    assert maxdiff <= 0.005, f"la suma territorial no cuadra con España (máx {maxdiff})"
    print(f"DIM_TERRITORIO {len(dim_out)} territorios · {dim_out['CCAA ID'].nunique()} CCAA")
    print(f"FACT_TERRITORIAL {len(out):,} filas · cuadra con España (máx dif {maxdiff:.4f})")


if __name__ == "__main__":
    main()
