"""Capas del mapa."""
import pandas as pd
import pydeck as pdk
from .config import BIVARIADA, ESCALA, GUINDA, MAPA_BASE, TIPO_UNIDAD


def rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def cortes(valores):
    """Límites superiores de los tres primeros rangos (cuartiles)."""
    return [int(valores.quantile(q)) for q in (0.25, 0.5, 0.75)]


def color_escala(valores, limites):
    return [rgb(ESCALA[sum(v > c for c in limites)]) for v in valores]


def capa_hex(df, columnas):
    return pdk.Layer("H3HexagonLayer", df[["h3", "color"] + columnas], get_hexagon="h3",
                     get_fill_color="color", opacity=0.75, stroked=False, extruded=False,
                     pickable=True)


def capa_puntos(df):
    p = df[["nom_estab", "nombre_act", "per_ocu", "tipoUniEco"]].astype(str)
    p["lon"] = df["longitud"].astype(float).round(5)
    p["lat"] = df["latitud"].astype(float).round(5)
    p["color"] = [rgb(TIPO_UNIDAD.get(t, "#777777")) for t in p["tipoUniEco"]]
    return pdk.Layer("ScatterplotLayer", p, get_position="[lon, lat]", get_fill_color="color",
                     get_radius=60, radius_min_pixels=3, radius_max_pixels=10, pickable=True)


def capa_poligonos(features):
    return pdk.Layer("GeoJsonLayer", {"type": "FeatureCollection", "features": features},
                     filled=True, stroked=True, get_fill_color="properties.color", opacity=0.75,
                     get_line_color=[255, 255, 255], line_width_min_pixels=0.5, pickable=True)


def dibujar(capa, contornos, centro: pd.DataFrame, zoom, tooltip):
    borde = pdk.Layer("GeoJsonLayer", contornos, filled=False, stroked=True,
                      get_line_color=rgb(GUINDA) + [170], line_width_min_pixels=1)
    lat = float(centro["lat"].mean()) if len(centro) else 19.43
    lon = float(centro["lon"].mean()) if len(centro) else -99.13
    st_deck = pdk.Deck(
        layers=[capa, borde], map_style=MAPA_BASE,
        initial_view_state=pdk.ViewState(latitude=lat, longitude=lon, zoom=zoom),
        tooltip={"html": tooltip, "style": {"backgroundColor": GUINDA, "color": "white"}})
    return st_deck
