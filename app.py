import streamlit as st
import pandas as pd
import pydeck as pdk
import json

# 1. Configuración de página
st.set_page_config(
    page_title="Observatorio de Cuidados ZMVM | UNRC",
    page_icon="🏫",
    layout="wide"
)

st.markdown("""
    <style>
    .stMetric {
        background-color: #F7F4F5;
        border-left: 4px solid #6A1B2A;
        padding: 10px 15px;
        border-radius: 4px;
    }
    h1, h2, h3 { color: #6A1B2A; }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def cargar_datos():
    with open("data/capa_zona_metro_valle2026.geojson.json", "r", encoding="utf-8") as f:
        zmvm_geo = json.load(f)
    denue = pd.read_parquet("data/denue.parquet")
    
    # Precalcular orden de estados (menor a mayor registros: Morelos/Hidalgo primero)
    estados_ordenados = denue["entidad"].dropna().value_counts(ascending=True).index.tolist()
    
    # Precalcular catálogo {estado: ["Todos los municipios", ...]} una sola vez en caché
    catalogo_mun = {
        ent: ["Todos los municipios"] + sorted(grp["municipio"].dropna().unique().tolist())
        for ent, grp in denue.groupby("entidad", sort=False)
    }
    return zmvm_geo, denue, estados_ordenados, catalogo_mun

zmvm_geo, df_denue, estados_ordenados, catalogo_mun = cargar_datos()

# Sidebar institucional UNRC
with st.sidebar:
    st.markdown("### Universidad Nacional Rosario Castellanos")
    st.caption("Licenciatura en Ciencias de Datos para Negocios • 7° Semestre")
    st.divider()
    st.info(
        "**Arquitectura del Observatorio:**\n"
        "- **Mapa:** Registros censales y DENUE.\n"
        "- **Paneles ENASIC/ENUT:** Microdatos INEGI procesados por separado (capa Oro, umbral ≥5/10 casos)."
    )

st.title("Observatorio de Datos: Economía del Cuidado Infantil (0–11 años)")
st.markdown("**Zona Metropolitana del Valle de México (ZMVM)** — Versión Beta")

# Definición de las 4 pestañas estructurales
tab_mapa, tab_enasic, tab_enut, tab_politica = st.tabs([
    "🗺️ 1. Mapa Territorial (DENUE + ZMVM)",
    "📊 2. Brecha de Recepción (ENASIC 2022)",
    "⏱️ 3. Carga Horaria y Género (ENUT 2024)",
    "🏛️ 4. Propuesta: Mercomuna de Cuidados"
])

# --- PESTAÑA 1: MAPA TERRITORIAL (ACTIVA HOY) ---
with tab_mapa:
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        estado_sel = st.selectbox(
            "Estado", 
            options=estados_ordenados, 
            index=0  # Inicia automáticamente en el de menor volumen (Morelos o Hidalgo)
        )
    
    with col_f2:
        municipios_disp = catalogo_mun.get(estado_sel, ["Todos los municipios"])
        municipio_sel = st.selectbox(
            "Municipio / Alcaldía", 
            options=municipios_disp, 
            index=0
        )

    # Filtrado directo uno a uno
    if municipio_sel != "Todos los municipios":
        df_filt = df_denue[
            (df_denue["entidad"] == estado_sel) & 
            (df_denue["municipio"] == municipio_sel)
        ].copy()
        zoom_mapa = 12.2
    else:
        df_filt = df_denue[df_denue["entidad"] == estado_sel].copy()
        zoom_mapa = 10.2

    c1, c2, c3 = st.columns(3)
    c1.metric("Establecimientos visibles", f"{len(df_filt):,}")
    c2.metric("Oferta Fija", f"{(df_filt['tipoUniEco'] == 'Fijo').sum():,}")
    c3.metric("Oferta Semifija", f"{(df_filt['tipoUniEco'] == 'Semifijo').sum():,}")

    df_filt["color"] = df_filt["tipoUniEco"].map({
        "Fijo": [106, 27, 42, 200],
        "Semifijo": [181, 154, 87, 200]
    })

    capa_zmvm = pdk.Layer(
        "GeoJsonLayer",
        data=zmvm_geo,
        stroked=True,
        filled=True,
        get_fill_color=[106, 27, 42, 18],
        get_line_color=[106, 27, 42, 160],
        get_line_width=120,
        pickable=False,
    )

    capa_denue = pdk.Layer(
        "ScatterplotLayer",
        data=df_filt,
        get_position="[longitud, latitud]",
        get_fill_color="color",
        get_radius=120,
        radius_min_pixels=4,
        radius_max_pixels=12,
        pickable=True,
    )

    lat_centro = float(df_filt["latitud"].mean()) if not df_filt.empty else 19.4326
    lon_centro = float(df_filt["longitud"].mean()) if not df_filt.empty else -99.1332

    st.pydeck_chart(pdk.Deck(
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        initial_view_state=pdk.ViewState(
            latitude=lat_centro, 
            longitude=lon_centro, 
            zoom=zoom_mapa
        ),
        layers=[capa_zmvm, capa_denue],
        tooltip={
            "html": "<b>{nom_estab}</b><br/>Municipio: {municipio}<br/>Tipo: {tipoUniEco} ({nombre_act})<br/>Personal aprox.: {per_ocu}",
            "style": {"backgroundColor": "#6A1B2A", "color": "white"}
        }
    ))
    st.caption("Próxima actualización: Integración de malla hexagonal H3 (res. 8 y 9), Índice de Marginación Urbana (CONAPO) y accesibilidad 2SFCA.")

# --- PESTAÑA 2: ENASIC 2022 (ESTRUCTURA PREPARADA) ---
with tab_enasic:
    st.subheader("Brecha de Recepción Efectiva y Condiciones de Personas Cuidadoras (ENASIC 2022)")
    st.warning("🚧 **Módulo en integración (Capa Oro PySpark):** Los indicadores desagregados para CDMX y Estado de México se encuentran en proceso de validación bajo reglas de confidencialidad (mínimo 5 casos sin expandir; 10 casos en cruces con discapacidad).")
    
    k1, k2, k3 = st.columns(3)
    k1.metric("Mujeres cuidadoras (Ref. Nacional)", "75.0%", "24M mujeres vs 7.9M hombres")
    k2.metric("Cuidadoras principales activas", "51.0%", "-32 pp frente a hombres (83%)")
    k3.metric("Población infantil 0–5 años (Ref.)", "10.3 M", "Demanda potencial nacional")
    
    st.markdown("""
    **Indicadores programados en este panel (`EnasicGold`):**
- **Brecha de recepción efectiva (0–5 y 6–11 años):** Demanda potencial frente a recepción real por entidad (CDMX / Edomex).
- **Penalización laboral por cuidados:** Condición de actividad (`COND_AEE`) de personas cuidadoras principales por sexo.
- **Precariedad y prestaciones (`TPOB_CUI`):** Acceso a servicio médico, AFORE/SAR, vacaciones y guardería según cuidado remunerado vs. no remunerado.
    """)

# --- PESTAÑA 3: ENUT 2024 (ESTRUCTURA PREPARADA) ---
with tab_enut:
    st.subheader("Carga Horaria de Cuidado Infantil y Uso del Tiempo (ENUT 2024)")
    st.warning("🚧 **Módulo en integración (Capa Oro PySpark):** Extracción de `TVAR_CREA` (`CUID_INT_0A5_SIN_CP` y `CUID_INT_0A5_CON_CP`) por entidad y condición de actividad.")
    
    t1, t2, t3 = st.columns(3)
    t1.metric("Horas semanales mujeres (Ref. ENUT 2024)", "39.7 hrs", "Trabajo doméstico y de cuidados")
    t2.metric("Horas semanales hombres (Ref. ENUT 2024)", "18.2 hrs", "Brecha de +21.5 hrs semanales")
    t3.metric("Valor económico TNRH (CSTNRHM 2024)", "23.9% PIB", ">72% aportado por mujeres")

    st.markdown("""
    **Indicadores programados en este panel (`EnutGold`):**
- **Tiempo de cuidado directo (0–5 años):** Comparativa con cuidados pasivos (`CON_CP`) vs. sin cuidados pasivos (`SIN_CP`).
- **Desagregación territorial:** Comparativa Ciudad de México vs. Estado de México y resto del país.
- **Tensión trabajo remunerado vs. cuidado:** Horas semanales según condición de actividad económica.
    """)

# --- PESTAÑA 4: POLÍTICA PÚBLICA Y VALOR COMPARTIDO ---
with tab_politica:
    st.subheader("De la Disponibilidad a la Asequibilidad: Extensión de MERCOMUNA a Cuidados")
    st.markdown("""
    **Hallazgo central:** La existencia física de guarderías o estancias privadas en una celda H3 no garantiza el acceso para hogares en alta marginación.
    
    **Propuesta de intervención:**
1. **Focalización territorial:** Identificar hexágonos críticos (`alta marginación CONAPO + bajo acceso público 2SFCA + alta carga femenina`).
2. **Instrumento de política pública:** Extender el esquema de vales locales **MERCOMUNA** (CDMX) para subsidiar servicios de cuidado infantil en estancias certificadas y redes comunitarias.
3. **Sustento socioeconómico (SHCP / CEPEP):** Monetización mediante costo de reemplazo especialista (SINCO 5222: $80 MXN/hora), con punto de equilibrio en **1,176 horas liberadas/mes** (TSD 10%).
    """)