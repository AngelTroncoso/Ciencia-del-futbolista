import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.data import load_players
from utils.engine import IDEAL_PROFILE
from utils.styles import inject_css

inject_css()

POSITIONS_ES = {
    "GK": "Portero", "CB": "Central", "LB": "Lateral izq.", "RB": "Lateral der.",
    "DM": "Pivote", "CM": "Centrocampista", "AM": "Mediapunta",
    "LW": "Extremo izq.", "RW": "Extremo der.", "ST": "Delantero",
}

st.title("Ciencia del futbolista perfecto")
st.markdown(
    "Requisitos fisicos por demarcacion segun la literatura cientifica. Los valores "
    "son rangos tipicos de futbolistas de elite; usalos como referencia al ajustar los "
    "pesos del constructor de equipo."
)

st.header("Requisitos por demarcacion", divider="green")
req = pd.DataFrame([
    {"Demarcacion": "Portero", "Altura ideal (cm)": "188-195",
     "VO2max (ml/kg/min)": "45-55", "Sprint max (km/h)": "no decisivo",
     "Clave fisica": "Envergadura, potencia de salto y agilidad de reaccion"},
    {"Demarcacion": "Central", "Altura ideal (cm)": "183-190",
     "VO2max (ml/kg/min)": "55-65", "Sprint max (km/h)": "30-34",
     "Clave fisica": "Fuerza en duelos aereos y estatura para balones largos"},
    {"Demarcacion": "Lateral", "Altura ideal (cm)": "175-182",
     "VO2max (ml/kg/min)": "60-70", "Sprint max (km/h)": "32-36",
     "Clave fisica": "Sprints repetidos por banda durante 90 minutos"},
    {"Demarcacion": "Centrocampista", "Altura ideal (cm)": "172-182",
     "VO2max (ml/kg/min)": "62-72", "Sprint max (km/h)": "30-34",
     "Clave fisica": "Mayor distancia recorrida por partido (10-12 km)"},
    {"Demarcacion": "Extremo", "Altura ideal (cm)": "170-180",
     "VO2max (ml/kg/min)": "58-68", "Sprint max (km/h)": "33-37",
     "Clave fisica": "Aceleracion y velocidad punta en distancias cortas"},
    {"Demarcacion": "Delantero", "Altura ideal (cm)": "175-188",
     "VO2max (ml/kg/min)": "55-68", "Sprint max (km/h)": "33-36",
     "Clave fisica": "Explosividad en los primeros metros y remate"},
])
st.dataframe(req, hide_index=True)

st.header("Hallazgos clave de la literatura", divider="green")
findings = [
    ("Distancia por partido",
     "Los jugadores de elite recorren 10-12 km por partido, con 150-250 acciones intensas "
     "breves y un sprint cada ~90 segundos (Stolen et al., 2005; Bangsbo et al., 2006)."),
    ("El sprint decide",
     "Los sprints en linea recta son la accion mas frecuente antes de un gol, sobre todo "
     "los primeros metros de aceleracion (Faude et al., 2012)."),
    ("Velocidad punta",
     "Los sprints maximos de futbolistas de elite alcanzan 30-36 km/h y la mayoria ocurren "
     "en distancias menores a 30 metros (Haugen et al., 2014)."),
    ("La resistencia aerobica manda en el centro del campo",
     "El VO2max de un futbolista de elite ronda 55-70 ml/kg/min; los centrocampistas, los que "
     "mas corren, presentan los valores mas altos (Stolen et al., 2005)."),
    ("Altura segun demarcacion",
     "Porteros y centrales son significativamente mas altos y pesados; los extremos y "
     "mediapuntas, mas bajos y agiles (Reilly et al., 2000; Bloomfield et al., 2007)."),
    ("El cansancio final",
     "El rendimiento cae en los ultimos 15 minutos: la distancia de sprint y el numero de "
     "acciones intensas disminuyen (Mohr et al., 2003). Eso explica el peso de la resistencia."),
    ("Lesiones y fisico",
     "Los isquiotibiales son la lesion muscular mas frecuente en futbol profesional; un buen "
     "trabajo de fuerza y resistencia reduce el riesgo (Ekstrand et al., 2011)."),
]
for title, body in findings:
    with st.container(border=True):
        st.subheader(title)
        st.write(body)

st.header("Perfil fisico de los jugadores de la base de datos", divider="green")
df = load_players().copy()
df["demarcacion"] = df["posicion"].map(POSITIONS_ES)

st.caption("Velocidad frente a resistencia estimadas; cada punto es un jugador legendario.")
st.scatter_chart(df, x="velocidad", y="resistencia", color="demarcacion", size="altura_cm")

st.subheader("Altura por demarcacion")
height_stats = (
    df.groupby("demarcacion")["altura_cm"].agg(["min", "max"]).reset_index()
    .rename(columns={"min": "Minima", "max": "Maxima"})
)
st.bar_chart(height_stats, x="demarcacion", y=["Minima", "Maxima"], horizontal=True)

with st.expander("Referencias bibliograficas"):
    st.markdown(
        "- Stolen, T. et al. (2005). *Physiology of soccer: an update*. Sports Medicine, 35(6).\n"
        "- Bangsbo, J. et al. (2006). *Physical and metabolic demands of training and match-play in "
        "the elite football player*. Journal of Sports Sciences, 24(7).\n"
        "- Faude, O., Koch, T. y Meyer, T. (2012). *Straight sprinting is the most frequent action in "
        "goal situations in professional football*. Journal of Sports Sciences, 30(7).\n"
        "- Reilly, T. et al. (2000). *Anthropometric and physiological predispositions for elite "
        "soccer*. Journal of Sports Sciences, 18(9).\n"
        "- Bloomfield, J., Polman, R. y Butterly, R. (2007). *Physical demands of different positions "
        "in FA Premier League soccer*. Journal of Sports Science and Medicine, 6.\n"
        "- Mohr, M., Krustrup, P. y Bangsbo, J. (2003). *Match performance of high-standard soccer "
        "players*. Journal of Sports Sciences, 21.\n"
        "- Ekstrand, J., Hagglund, M. y Walden, M. (2011). *Epidemiology of muscle injuries in "
        "professional football*. American Journal of Sports Medicine, 39(6).\n"
        "- Haugen, T. et al. (2014). *The training and development of elite sprint performance*. "
        "Sports Medicine."
    )

# ════════════════════════════════════════════════════════════════════════════
# NEW: Tactical heatmaps by position
# ════════════════════════════════════════════════════════════════════════════
st.header("Mapas de calor tácticos por posición", divider="green")
st.markdown(
    "Zona de cobertura típica de cada demarcación sobre un campo de 68×105 m "
    "(normalizado 0-1). Los tonos más intensos indican mayor densidad de presencia."
)

# Zone coverage definitions: each entry is (x_min, x_max, y_min, y_max) in 0-1 space
# Field: x=width(68), y=length(105)
_ZONE_DEFS: dict[str, dict] = {
    "GK":  {"x": (0.15, 0.85), "y": (0.00, 0.19)},
    "CB":  {"x": (0.15, 0.85), "y": (0.15, 0.43)},
    "LB":  {"x": (0.00, 0.30), "y": (0.15, 0.62)},
    "RB":  {"x": (0.70, 1.00), "y": (0.15, 0.62)},
    "DM":  {"x": (0.25, 0.75), "y": (0.33, 0.57)},
    "CM":  {"x": (0.15, 0.85), "y": (0.24, 0.71)},
    "AM":  {"x": (0.20, 0.80), "y": (0.52, 0.81)},
    "LW":  {"x": (0.00, 0.30), "y": (0.52, 0.90)},
    "RW":  {"x": (0.70, 1.00), "y": (0.52, 0.90)},
    "ST":  {"x": (0.20, 0.80), "y": (0.71, 1.00)},
}

_POS_LABELS = {
    "GK": "Portero", "CB": "Central", "LB": "Lateral izq.", "RB": "Lateral der.",
    "DM": "Pivote", "CM": "Centrocampista", "AM": "Mediapunta",
    "LW": "Extremo izq.", "RW": "Extremo der.", "ST": "Delantero",
}

GRID_W, GRID_H = 68, 105


def _build_heatmap(pos_key: str) -> np.ndarray:
    """Return a (GRID_H, GRID_W) float array for the given position."""
    zone = _ZONE_DEFS[pos_key]
    xs = int(zone["x"][0] * GRID_W), int(zone["x"][1] * GRID_W)
    ys = int(zone["y"][0] * GRID_H), int(zone["y"][1] * GRID_H)
    grid = np.zeros((GRID_H, GRID_W), dtype=float)
    # Gaussian-like peak at centre of zone
    cx = (xs[0] + xs[1]) / 2
    cy = (ys[0] + ys[1]) / 2
    sx = max(1, (xs[1] - xs[0]) / 3)
    sy = max(1, (ys[1] - ys[0]) / 3)
    yy, xx = np.ogrid[:GRID_H, :GRID_W]
    grid = np.exp(-((xx - cx) ** 2 / (2 * sx ** 2) + (yy - cy) ** 2 / (2 * sy ** 2)))
    return grid


selected_pos_hm = st.selectbox(
    "Selecciona posición",
    list(_ZONE_DEFS.keys()),
    format_func=lambda k: f"{k} — {_POS_LABELS[k]}",
    key="ciencia_heatmap_pos",
)

hm_data = _build_heatmap(selected_pos_hm)

fig_hm = px.imshow(
    hm_data,
    color_continuous_scale=[
        [0.0, "rgba(27,94,32,0.8)"],
        [0.3, "rgba(0,128,60,0.9)"],
        [0.7, "rgba(0,220,100,1.0)"],
        [1.0, "rgba(240,255,120,1.0)"],
    ],
    origin="lower",
    aspect="auto",
    template="plotly_dark",
    labels={"color": "Densidad"},
    title=f"Zona de cobertura — {selected_pos_hm} ({_POS_LABELS[selected_pos_hm]})",
)
fig_hm.update_layout(
    paper_bgcolor="#0e1117",
    plot_bgcolor="#1b5e20",
    xaxis=dict(title="Anchura (0-68 m)", showgrid=False),
    yaxis=dict(title="Longitud (0-105 m)", showgrid=False),
    coloraxis_showscale=True,
    margin=dict(l=20, r=20, t=50, b=20),
    height=420,
)
# Draw field centre line
fig_hm.add_hline(y=GRID_H / 2, line_dash="dash", line_color="white", opacity=0.5)
st.plotly_chart(fig_hm, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
# NEW: Compare positions — side-by-side radar + key metrics
# ════════════════════════════════════════════════════════════════════════════
st.header("Comparar posiciones", divider="green")

_all_pos = list(IDEAL_PROFILE.keys())
cp1, cp2 = st.columns(2)
pos_a = cp1.selectbox("Posición A", _all_pos, index=0, key="cmp_pos_a",
                      format_func=lambda k: f"{k} — {_POS_LABELS[k]}")
pos_b = cp2.selectbox("Posición B", _all_pos, index=4, key="cmp_pos_b",
                      format_func=lambda k: f"{k} — {_POS_LABELS[k]}")

_attrs_ciencia = ["velocidad", "resistencia", "fuerza", "agilidad", "tecnica"]
_attr_labels = ["Velocidad", "Resistencia", "Fuerza", "Agilidad", "Técnica"]

ideal_a = IDEAL_PROFILE[pos_a]
ideal_b = IDEAL_PROFILE[pos_b]

vals_a_c = [ideal_a[a] for a in _attrs_ciencia] + [ideal_a[_attrs_ciencia[0]]]
vals_b_c = [ideal_b[a] for a in _attrs_ciencia] + [ideal_b[_attrs_ciencia[0]]]
labels_c2 = _attr_labels + [_attr_labels[0]]

fig_cmp = go.Figure()
fig_cmp.add_trace(
    go.Scatterpolar(
        r=vals_a_c, theta=labels_c2, fill="toself",
        fillcolor="rgba(0,166,82,0.35)", line=dict(color="#00a652", width=2),
        name=f"{pos_a} ({_POS_LABELS[pos_a]})",
    )
)
fig_cmp.add_trace(
    go.Scatterpolar(
        r=vals_b_c, theta=labels_c2, fill="toself",
        fillcolor="rgba(240,192,64,0.25)", line=dict(color="#f0c040", width=2),
        name=f"{pos_b} ({_POS_LABELS[pos_b]})",
    )
)
fig_cmp.update_layout(
    polar=dict(
        bgcolor="#161a23",
        radialaxis=dict(visible=True, range=[0, 100], color="#8b93a7", gridcolor="#2a2f3e"),
        angularaxis=dict(color="#fafafa", gridcolor="#2a2f3e"),
    ),
    paper_bgcolor="#0e1117",
    font=dict(color="#fafafa"),
    legend=dict(orientation="h", yanchor="bottom", y=-0.2, x=0.5, xanchor="center"),
    margin=dict(l=40, r=40, t=40, b=60),
    height=420,
)
st.plotly_chart(fig_cmp, use_container_width=True)

# Key metrics comparison text
st.subheader("Métricas clave")
_HEIGHT_RANGES = {
    "GK": "188-195 cm", "CB": "183-190 cm", "LB": "175-182 cm", "RB": "175-182 cm",
    "DM": "175-183 cm", "CM": "172-182 cm", "AM": "172-182 cm",
    "LW": "170-180 cm", "RW": "170-180 cm", "ST": "175-188 cm",
}
_VO2MAX = {
    "GK": "45-55", "CB": "55-65", "LB": "60-70", "RB": "60-70",
    "DM": "60-68", "CM": "62-72", "AM": "58-68",
    "LW": "58-68", "RW": "58-68", "ST": "55-68",
}
_SPRINT = {
    "GK": "no decisivo", "CB": "30-34", "LB": "32-36", "RB": "32-36",
    "DM": "30-34", "CM": "30-34", "AM": "31-35",
    "LW": "33-37", "RW": "33-37", "ST": "33-36",
}

km1, km2 = st.columns(2)
for col_m, pos_m, label_m in [(km1, pos_a, _POS_LABELS[pos_a]), (km2, pos_b, _POS_LABELS[pos_b])]:
    col_m.markdown(
        f"""
        <div class="card">
            <h4 style="color:#00a652; margin-top:0;">{pos_m} — {label_m}</h4>
            <p><b>Altura ideal:</b> {_HEIGHT_RANGES.get(pos_m, 'N/A')}</p>
            <p><b>VO2max (ml/kg/min):</b> {_VO2MAX.get(pos_m, 'N/A')}</p>
            <p><b>Sprint máx (km/h):</b> {_SPRINT.get(pos_m, 'N/A')}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
