import streamlit as st

from src import datos, historia, mapa, ui
from src.config import CAPITULOS, TODA, TODOS

st.set_page_config(page_title="Observatorio de Cuidados ZMVM | UNRC", page_icon="🏫", layout="wide")
ui.estilo()
hexes, denue, censo, contornos, nombres = datos.cargar()
etiqueta = dict(zip(nombres.cve, nombres.municipio))

with st.sidebar:
    st.markdown("### Universidad Nacional Rosario Castellanos")
    st.caption("Licenciatura en Ciencias de Datos para Negocios • 7° Semestre")
    st.divider()
    estado = st.selectbox("Estado", [TODA] + sorted(nombres.estado.unique()))
    opciones = [] if estado == TODA else list(nombres[nombres.estado == estado].sort_values("municipio").cve)
    cve = st.selectbox("Municipio / Alcaldía", [TODOS] + opciones, disabled=estado == TODA,
                       format_func=lambda c: etiqueta.get(c, c))

st.title("Economía del cuidado infantil (0–11 años)")
st.markdown("**Zona Metropolitana del Valle de México** — una historia en seis pasos")

capitulo = st.radio("Paso", list(CAPITULOS), horizontal=True, label_visibility="collapsed")
pregunta, explicacion = CAPITULOS[capitulo]
st.subheader(pregunta)
st.write(explicacion)

h = datos.filtrar(hexes, estado, cve)
funcion = historia.FUNCIONES[list(CAPITULOS).index(capitulo)]
capa, tooltip, leyenda = funcion(h, denue=denue, censo=censo, contornos=contornos, estado=estado, cve=cve)

if capa is None:
    st.info("No hay datos para esta selección.")
else:
    col_mapa, col_leyenda = st.columns([3, 1])
    with col_mapa:
        claves = datos.filtrar(nombres, estado, cve).cve
        bordes = {"type": "FeatureCollection", "features": [contornos[c] for c in claves]}
        zoom = 12 if cve != TODOS else (9.5 if estado != TODA else 9)
        st.pydeck_chart(mapa.dibujar(capa, bordes, h, zoom, tooltip), height=560)
    with col_leyenda:
        leyenda()

with st.expander("¿Cómo se calculó y qué no dice este mapa?"):
    st.markdown("""
- Los grupos de marginación y acceso son **comparativos**. "Mejor acceso" no significa suficiente.
- El acceso (2SFCA, 1 km en línea recta) usa personal ocupado como aproximación de capacidad.
  No mide cupos, costo ni calidad.
- Los filtros de tipo y sector solo afectan el paso 4; el acceso se calculó con anterioridad.
- Las cifras del censo corresponden a manzanas urbanas, con valores reservados estimados.
- Fuentes: INEGI (Censo 2020, DENUE, Marco Geoestadístico) y CONAPO (marginación urbana 2020).
""")
