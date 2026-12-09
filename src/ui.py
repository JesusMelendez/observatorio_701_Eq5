"""Estilo y leyendas."""
import streamlit as st
from .config import BIVARIADA, ESCALA, GUINDA

MAR = ["Baja", "Media", "Alta"]
ACC = ["Mejor", "Intermedio", "Menor"]


def estilo():
    st.markdown(f"""<style>
    [data-testid="stMetric"] {{background:#F7F4F5; border-left:4px solid {GUINDA};
        padding:10px 15px; border-radius:4px;}}
    h1, h2, h3 {{color:{GUINDA} !important;}}
    </style>""", unsafe_allow_html=True)


def leyenda_lista(items):
    html = "".join(
        f'<div style="margin:4px 0"><span style="display:inline-block;width:18px;height:14px;'
        f'background:{color};border:1px solid #ccc;margin-right:8px"></span>{texto}</div>'
        for color, texto in items)
    st.markdown(html, unsafe_allow_html=True)


def leyenda_escala(limites, unidad):
    a, b, c = limites
    textos = [f"Hasta {a:,}", f"Más de {a:,} y hasta {b:,}", f"Más de {b:,} y hasta {c:,}", f"Más de {c:,}"]
    st.markdown(f"**{unidad}**")
    leyenda_lista(zip(ESCALA, textos))


def leyenda_bivariada():
    filas = ""
    for a in (2, 1, 0):
        celdas = "".join(f'<td style="background:{BIVARIADA[(m, a)]};width:46px;height:32px"></td>'
                         for m in range(3))
        filas += f"<tr><td>{ACC[a]}</td>{celdas}</tr>"
    pie = "".join(f"<td>{m}</td>" for m in MAR)
    st.markdown("**Acceso** (filas) y **marginación** (columnas)")
    st.markdown(f'<table style="font-size:12px">{filas}<tr><td></td>{pie}</tr></table>',
                unsafe_allow_html=True)
    st.markdown("**Rojo oscuro:** lo más urgente")
