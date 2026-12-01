"""Coach's Own Team — upload a CSV and analyse the squad."""
from __future__ import annotations

import io

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.engine import ATTRS, IDEAL_PROFILE
from utils.i18n import T
from utils.pdf_export import generate_team_pdf
from utils.styles import inject_css

inject_css()

# ── Language selector ──────────────────────────────────────────────────────────
if "lang" not in st.session_state:
    st.session_state["lang"] = "Español"

st.sidebar.selectbox(T("lang_selector"), ["Español", "English"], key="lang")

# ── Title ─────────────────────────────────────────────────────────────────────
st.title(T("mi_equipo_title"))
st.markdown(T("mi_equipo_subtitle"))

# ── Template CSV ──────────────────────────────────────────────────────────────
REQUIRED_COLS = ["nombre", "posicion", "altura_cm", "velocidad", "resistencia", "fuerza", "agilidad", "tecnica"]

TEMPLATE_CSV = """nombre,posicion,altura_cm,velocidad,resistencia,fuerza,agilidad,tecnica
Carlos García,ST,183,78,74,80,76,85
Alejandro López,CM,175,70,88,66,82,90
María Sánchez,GK,182,52,60,78,86,72
"""

st.download_button(
    label=T("download_template"),
    data=TEMPLATE_CSV,
    file_name="plantilla_equipo.csv",
    mime="text/csv",
)

# ── File uploader ─────────────────────────────────────────────────────────────
uploaded = st.file_uploader(T("upload_csv"), type=["csv"])

if uploaded is None:
    st.info("⬆️ " + T("upload_csv"))
    st.stop()

# ── Parse and validate ────────────────────────────────────────────────────────
try:
    team_df = pd.read_csv(uploaded)
except Exception as exc:
    st.error(str(exc))
    st.stop()

missing = [c for c in REQUIRED_COLS if c not in team_df.columns]
if missing:
    st.error(T("invalid_csv") + f" (missing: {', '.join(missing)})")
    st.stop()

# Coerce numeric columns
for col in ["altura_cm"] + ATTRS:
    team_df[col] = pd.to_numeric(team_df[col], errors="coerce").fillna(0)

# ── Team table ────────────────────────────────────────────────────────────────
st.header(T("team_table_title"), divider="green")

col_config: dict = {}
for attr in ATTRS:
    col_config[attr] = st.column_config.ProgressColumn(attr.capitalize(), min_value=0, max_value=100)

st.dataframe(team_df, hide_index=True, column_config=col_config, use_container_width=True)

# ── Gaps vs ideal profile ─────────────────────────────────────────────────────
st.header(T("gaps_title"), divider="green")

# Map common position names to IDEAL_PROFILE keys
_POS_MAP = {
    "portero": "GK", "gk": "GK", "goalkeeper": "GK",
    "central": "CB", "cb": "CB", "defensa central": "CB",
    "lateral izq": "LB", "lateral izquierdo": "LB", "lb": "LB",
    "lateral der": "RB", "lateral derecho": "RB", "rb": "RB",
    "pivote": "DM", "dm": "DM", "mediocentro defensivo": "DM",
    "centrocampista": "CM", "cm": "CM", "mediocampista": "CM",
    "mediapunta": "AM", "am": "AM",
    "extremo izq": "LW", "extremo izquierdo": "LW", "lw": "LW",
    "extremo der": "RW", "extremo derecho": "RW", "rw": "RW",
    "delantero": "ST", "st": "ST", "striker": "ST",
}

def _resolve_pos(raw: str) -> str:
    return _POS_MAP.get(str(raw).strip().lower(), str(raw).strip().upper())

gap_rows = []
for _, row in team_df.iterrows():
    pos_key = _resolve_pos(row["posicion"])
    ideal = IDEAL_PROFILE.get(pos_key)
    if ideal is None:
        continue
    for attr in ATTRS:
        current = row[attr]
        id_val = ideal[attr]
        deficit = id_val - current
        if deficit > 0:
            gap_rows.append({
                T("name"): row["nombre"],
                T("position"): pos_key,
                T("attribute"): attr.capitalize(),
                T("gap_current"): int(current),
                T("gap_ideal"): id_val,
                T("gap_deficit"): int(deficit),
            })

gaps_df = pd.DataFrame(gap_rows)

if gaps_df.empty:
    st.success("✅ No se detectaron déficits: todos los jugadores superan el perfil ideal.")
else:
    st.dataframe(gaps_df, hide_index=True, use_container_width=True)

# ── Team radar vs ideal ───────────────────────────────────────────────────────
st.header(T("team_radar_title"), divider="green")

team_avg = {attr: float(team_df[attr].mean()) for attr in ATTRS}

# Overall ideal average (mean of all IDEAL_PROFILE values per attr)
ideal_avg = {
    attr: sum(IDEAL_PROFILE[pos][attr] for pos in IDEAL_PROFILE) / len(IDEAL_PROFILE)
    for attr in ATTRS
}

radar_labels = ["Velocidad", "Resistencia", "Fuerza", "Agilidad", "Técnica"]
team_vals = [team_avg[a] for a in ATTRS] + [team_avg[ATTRS[0]]]
ideal_vals = [ideal_avg[a] for a in ATTRS] + [ideal_avg[ATTRS[0]]]
labels_closed = radar_labels + [radar_labels[0]]

fig_radar = go.Figure()
fig_radar.add_trace(
    go.Scatterpolar(
        r=team_vals, theta=labels_closed, fill="toself",
        fillcolor="rgba(0,166,82,0.3)", line=dict(color="#00a652", width=2),
        name=T("radar_current"),
    )
)
fig_radar.add_trace(
    go.Scatterpolar(
        r=ideal_vals, theta=labels_closed, fill="toself",
        fillcolor="rgba(240,192,64,0.15)", line=dict(color="#f0c040", width=2, dash="dot"),
        name=T("radar_ideal"),
    )
)
fig_radar.update_layout(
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
st.plotly_chart(fig_radar, use_container_width=True)

# ── Positions needing reinforcement ──────────────────────────────────────────
st.header(T("positions_reinforce"), divider="green")

reinforce = []
for pos_key, ideal in IDEAL_PROFILE.items():
    pos_players = team_df[team_df["posicion"].apply(_resolve_pos) == pos_key]
    if pos_players.empty:
        continue
    for attr in ATTRS:
        avg_val = float(pos_players[attr].mean())
        threshold = ideal[attr] * 0.80
        if avg_val < threshold:
            reinforce.append({"Posición": pos_key, "Atributo": attr.capitalize(),
                               "Promedio equipo": round(avg_val, 1),
                               "Umbral (80% ideal)": round(threshold, 1)})

if reinforce:
    st.dataframe(pd.DataFrame(reinforce), hide_index=True, use_container_width=True)
else:
    st.success("✅ Ninguna posición cae por debajo del 80% del perfil ideal.")

# ── PDF export ────────────────────────────────────────────────────────────────
st.header(T("export_pdf"), divider="green")

team_name_input = st.text_input(T("team_name_label"), value="Mi Equipo FC")

if st.button(T("export_pdf")):
    with st.spinner("Generando PDF…"):
        pdf_bytes = generate_team_pdf(team_name_input, team_df, gaps_df)
    st.download_button(
        label="📄 Descargar PDF",
        data=pdf_bytes,
        file_name=f"{team_name_input.replace(' ', '_')}_informe.pdf",
        mime="application/pdf",
    )
