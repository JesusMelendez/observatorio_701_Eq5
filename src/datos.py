"""Lee los parquet de data/ una sola vez y solo con las columnas necesarias."""
import json
from pathlib import Path

import geopandas as gpd
import h3
import numpy as np
import pandas as pd
import streamlit as st

from .config import ARCHIVOS, ESTADOS, TODA, TODOS


def _municipios():
    m = gpd.read_parquet(ARCHIVOS["municipios"], columns=["CVE_ENT", "CVE_MUN", "NOMGEO", "geometry"])
    en_metros = np.abs(m.total_bounds).max() > 180
    if m.crs is None or (en_metros and m.crs.is_geographic):   # etiqueta de CRS equivocada
        m = m.set_crs(6372 if en_metros else 4326, allow_override=True)
    m = m.to_crs(6372)
    m["geometry"] = m.simplify(100)
    m["cve"] = m.CVE_ENT.astype(str).str.zfill(2) + m.CVE_MUN.astype(str).str.zfill(3)
    m["estado"] = m.cve.str[:2].map(ESTADOS)
    return m.to_crs(4326)


@st.cache_resource
def cargar():
    # cache_resource comparte las tablas entre sesiones: no modificarlas
    faltan = [p for p in ARCHIVOS.values() if not Path(p).exists()]
    if faltan:
        st.error("Faltan estos archivos: " + ", ".join(faltan) + ". Ajusta los nombres en src/config.py.")
        st.stop()

    m = _municipios()
    contornos = {f["properties"]["cve"]: f for f in json.loads(m[["cve", "NOMGEO", "geometry"]].to_json())["features"]}
    nombres = m[["cve", "estado", "NOMGEO"]].rename(columns={"NOMGEO": "municipio"})

    hexes = pd.read_parquet(ARCHIVOS["hex"], columns=["h3", "estado", "municipio", "ninos", "q_mar", "q_def"])
    hexes = hexes.merge(nombres, on=["estado", "municipio"], how="left")
    centros = [h3.cell_to_latlng(c) for c in hexes.h3]
    hexes["lat"] = [c[0] for c in centros]
    hexes["lon"] = [c[1] for c in centros]

    d = pd.read_parquet(ARCHIVOS["denue"], columns=[
        "nom_estab", "nombre_act", "per_ocu", "tipoUniEco", "tipo", "sector",
        "cve_ent", "cve_mun", "latitud", "longitud", "h3"])
    d["cve"] = d.cve_ent.astype(str).str.zfill(2) + d.cve_mun.astype(str).str.zfill(3)
    # el DENUE puede venir en resolución 9; se lleva a 8 para igualar la malla
    d["h3"] = [h3.cell_to_parent(c, 8) if h3.get_resolution(c) > 8 else c for c in d.h3.astype(str)]
    d = d.drop(columns=["cve_ent", "cve_mun"])
    d["estado"] = d.cve.str[:2].map(ESTADOS)
    for c in ["nombre_act", "per_ocu", "tipoUniEco", "tipo", "sector", "estado", "cve", "h3"]:
        d[c] = d[c].astype("category")

    censo = pd.read_parquet(ARCHIVOS["censo"], columns=["cves_mun", "pob_0_11", "mujeres_cuidadoras_pot"])
    censo = censo.groupby("cves_mun", as_index=False)[["pob_0_11", "mujeres_cuidadoras_pot"]].sum()
    censo = censo.rename(columns={"cves_mun": "cve"}).merge(nombres, on="cve")
    return hexes, d, censo, contornos, nombres


def filtrar(df, estado, cve):
    if estado != TODA:
        df = df[df["estado"] == estado]
    if cve != TODOS:
        df = df[df["cve"] == cve]
    return df
