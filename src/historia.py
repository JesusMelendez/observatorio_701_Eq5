"""Un capítulo = cifras + capa del mapa + leyenda."""
import streamlit as st
from . import mapa, ui
from .config import BIVARIADA, MARGINACION, TIPO_UNIDAD, TODOS
from .datos import filtrar


def preparar_hex(h):
    return h.assign(
        marg=h.q_mar.map(dict(enumerate(["baja", "media", "alta"]))),
        acc=h.q_def.map(dict(enumerate(["mejor", "intermedio", "menor"]))))


def ninez(h, **_):
    a, b = st.columns(2)
    a.metric("Niñas y niños de 0 a 11 años", f"{int(h.ninos.sum()):,}")
    b.metric("Zonas con población infantil", f"{len(h):,}")
    cortes = mapa.cortes(h.ninos)
    capa = mapa.capa_hex(h.assign(color=mapa.color_escala(h.ninos, cortes)), ["municipio", "ninos"])
    return capa, "<b>{municipio}</b><br/>Niñas y niños: {ninos}", lambda: ui.leyenda_escala(cortes, "Niñez por zona")


def cuidado(h, censo, contornos, estado, cve, **_):
    c = filtrar(censo, estado, cve)
    ninos, mujeres = int(c.pob_0_11.sum()), int(c.mujeres_cuidadoras_pot.sum())
    x, y, z = st.columns(3)
    x.metric("Niñas y niños (0–11)", f"{ninos:,}")
    y.metric("Mujeres de 12 años y más", f"{mujeres:,}")
    z.metric("Niñez por cada 100 mujeres", f"{ninos / mujeres * 100:.1f}" if mujeres else "—")
    c = c[c.mujeres_cuidadoras_pot > 0]
    if c.empty:
        return None, "", None
    razon = (c.pob_0_11 / c.mujeres_cuidadoras_pot * 100).round(1)
    base = censo.pob_0_11 / censo.mujeres_cuidadoras_pot.where(censo.mujeres_cuidadoras_pot > 0) * 100
    cortes = [round(float(base.quantile(q)), 1) for q in (0.25, 0.5, 0.75)]   # fijos para toda la ZMVM
    feats = [{"type": "Feature", "geometry": contornos[k]["geometry"],
              "properties": {"NOMGEO": n, "razon": float(r), "color": col}}
             for k, n, r, col in zip(c.cve, c.municipio, razon, mapa.color_escala(razon, cortes))]
    leyenda = lambda: ui.leyenda_escala(cortes, "Niñez por cada 100 mujeres")
    return mapa.capa_poligonos(feats), "<b>{NOMGEO}</b><br/>{razon} por cada 100 mujeres", leyenda


def marginacion(h, **_):
    alta = int(h.ninos[h.q_mar == 2].sum())
    total = int(h.ninos.sum())
    x, y = st.columns(2)
    x.metric("Niñez en zonas de marginación alta", f"{alta:,}")
    y.metric("Proporción de la niñez", f"{alta / total:.1%}" if total else "0%")
    d = preparar_hex(h)
    d["color"] = [mapa.rgb(MARGINACION[q]) for q in d.q_mar]
    capa = mapa.capa_hex(d, ["municipio", "ninos", "marg"])
    leyenda = lambda: ui.leyenda_lista(zip(MARGINACION, ["Baja", "Media", "Alta"]))
    return capa, "<b>{municipio}</b><br/>Marginación: {marg}<br/>Niñas y niños: {ninos}", leyenda


def oferta(h, denue, estado, cve, **_):
    d = filtrar(denue, estado, cve)
    tipos = st.multiselect("Tipo de establecimiento", sorted(d["tipo"].astype(str).unique()),
                           placeholder="Todos")
    sectores = st.multiselect("Sector", sorted(d["sector"].astype(str).unique()), placeholder="Todos")
    if tipos:
        d = d[d["tipo"].isin(tipos)]
    if sectores:
        d = d[d["sector"].isin(sectores)]

    a, b, c = st.columns(3)
    a.metric("Establecimientos", f"{len(d):,}")
    b.metric("Fijos", f"{int((d.tipoUniEco == 'Fijo').sum()):,}")
    c.metric("Semifijos", f"{int((d.tipoUniEco == 'Semifijo').sum()):,}")
    if d.empty:
        return None, "", None

    if cve != TODOS:   # detalle: pocos puntos
        capa = mapa.capa_puntos(d)
        tip = "<b>{nom_estab}</b><br/>{nombre_act}<br/>{tipoUniEco} · {per_ocu}"
        return capa, tip, lambda: ui.leyenda_lista([(v, k) for k, v in TIPO_UNIDAD.items()])

    # vista amplia: un hexágono por zona en lugar de miles de puntos
    n = d.groupby("h3", observed=True).size().reset_index(name="n")
    n["h3"] = n["h3"].astype(str)
    cortes = mapa.cortes(n.n)
    capa = mapa.capa_hex(n.assign(color=mapa.color_escala(n.n, cortes)), ["n"])
    return capa, "Establecimientos en la zona: {n}", lambda: ui.leyenda_escala(cortes, "Establecimientos por zona")


def _bivariado(h):
    h = preparar_hex(h)
    h["color"] = [mapa.rgb(BIVARIADA[k]) for k in zip(h.q_mar, h.q_def)]
    capa = mapa.capa_hex(h, ["municipio", "ninos", "marg", "acc"])
    tip = "<b>{municipio}</b><br/>Niñas y niños: {ninos}<br/>Marginación: {marg}<br/>Acceso: {acc}"
    return capa, tip


def _cifras(h):
    urgentes = int(h.ninos[(h.q_mar == 2) & (h.q_def == 2)].sum())
    total = int(h.ninos.sum())
    a, b = st.columns(2)
    a.metric("Niñez en zonas prioritarias", f"{urgentes:,}")
    b.metric("Proporción de la niñez", f"{urgentes / total:.1%}" if total else "0%")


def cruce(h, **_):
    _cifras(h)
    capa, tip = _bivariado(h)
    return capa, tip, ui.leyenda_bivariada


def prioridades(h, **_):
    _cifras(h)
    p = h[(h.q_mar == 2) & (h.q_def == 2)]
    if p.empty:
        return None, "", None
    capa, tip = _bivariado(p)

    def leyenda():
        ui.leyenda_lista([(BIVARIADA[(2, 2)], "Zona prioritaria")])
        top = (p.groupby("municipio").ninos.sum().nlargest(10)
               .rename("Niñez").reset_index().rename(columns={"municipio": "Municipio"}))
        st.markdown("**Municipios con más niñez prioritaria**")
        st.dataframe(top, hide_index=True)
    return capa, tip, leyenda


FUNCIONES = [ninez, cuidado, marginacion, oferta, cruce, prioridades]
