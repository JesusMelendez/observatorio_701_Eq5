"""Archivos, colores y textos. Si un archivo se llama distinto, cámbialo aquí."""
ARCHIVOS = {
    "hex": "data/hex_app.parquet",
    "denue": "data/denue_procesado2.parquet",
    "censo": "data/conapo_censo.parquet",
    "municipios": "data/zmvm_consolidado_MUN.parquet",
}
ESTADOS = {"09": "Ciudad de México", "13": "Hidalgo", "15": "Estado de México", "17": "Morelos"}
GUINDA = "#6A1B2A"
MAPA_BASE = "https://basemaps.cartocdn.com/gl/positron-gl-style/style.json"
TODA = "Toda la ZMVM"
TODOS = "Todos los municipios"

# (marginación, falta de acceso)
BIVARIADA = {(0, 0): "#ffffcc", (1, 0): "#fed976", (2, 0): "#fd8d3c",
             (0, 1): "#fbc4c0", (1, 1): "#fa9573", (2, 1): "#e8471d",
             (0, 2): "#d9679f", (1, 2): "#bd3568", (2, 2): "#800026"}
ESCALA = ["#ffffb2", "#fecc5c", "#fd8d3c", "#e31a1c"]
MARGINACION = ["#ffffcc", "#fd8d3c", "#800026"]
TIPO_UNIDAD = {"Fijo": "#6A1B2A", "Semifijo": "#B59A57"}

CAPITULOS = {
    "1 · La niñez": ("¿Dónde viven las niñas y los niños?",
                     "Cada hexágono es una zona. Entre más intenso el color, más población de 0 a 11 años."),
    "2 · El cuidado": ("¿Cuánta niñez hay por cada mujer que podría cuidarla?",
                       "Niñas y niños de 0 a 11 años por cada 100 mujeres de 12 años y más, por municipio. "
                       "Es una aproximación: el censo no registra quién cuida."),
    "3 · La marginación": ("¿Qué zonas viven con más carencias?",
                           "Las zonas se dividen en tres grupos según el índice de marginación urbana."),
    "4 · La oferta": ("¿Dónde están los establecimientos?",
                      "En la vista amplia se cuentan por zona. Elige un municipio para ver cada uno."),
    "5 · El cruce": ("¿Quién tiene menos a su alcance?",
                     "El color combina la marginación de la zona con su acceso a establecimientos a 1 km."),
    "6 · Prioridades": ("¿Dónde actuar primero?", "Zonas con marginación alta y menor acceso."),
}
