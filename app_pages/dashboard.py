"""Home dashboard — landing page for Ciencia del Futbolista Pro."""
import datetime
import random

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.data import load_players
from utils.engine import ATTRS, FORMATIONS, IDEAL_PROFILE
from utils.i18n import T
from utils.styles import inject_css

inject_css()

# ── Language selector ──────────────────────────────────────────────────────────
if "lang" not in st.session_state:
    st.session_state["lang"] = "Español"

st.sidebar.selectbox(
    T("lang_selector"),
    ["Español", "English"],
    key="lang",
)

# ── Hero header ───────────────────────────────────────────────────────────────
st.markdown(
    f"""
    <div style="text-align:center; padding:1.5rem 0 0.5rem;">
        <h1 style="font-size:2.6rem; margin-bottom:0.2rem;">{T("dashboard_title")}</h1>
        <p style="color:#8b93a7; font-size:1.1rem;">{T("dashboard_subtitle")}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── KPI cards ─────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
c1.metric(T("kpi_total_players"), 53)
c2.metric(T("kpi_positions"), 10)
c3.metric(T("kpi_formations"), len(FORMATIONS))
c4.metric(T("kpi_references"), 8)

st.divider()

# ── Attribute distribution violin plot ────────────────────────────────────────
st.subheader(T("section_distribution"))

df = load_players()
attr_labels = {
    "velocidad": "Velocidad / Speed",
    "resistencia": "Resistencia / Endurance",
    "fuerza": "Fuerza / Strength",
    "agilidad": "Agilidad / Agility",
    "tecnica": "Técnica / Technique",
}

import pandas as _pd

long_rows = []
for attr in ATTRS:
    for val in df[attr]:
        long_rows.append({"Atributo": attr_labels[attr], "Valor": val})
long_df = _pd.DataFrame(long_rows)

fig_violin = px.violin(
    long_df,
    x="Atributo",
    y="Valor",
    color="Atributo",
    box=True,
    points="all",
    color_discrete_sequence=px.colors.sequential.Greens_r,
    template="plotly_dark",
)
fig_violin.update_layout(
    paper_bgcolor="#0e1117",
    plot_bgcolor="#161a23",
    showlegend=False,
    margin=dict(l=20, r=20, t=20, b=20),
    height=380,
)
st.plotly_chart(fig_violin, use_container_width=True)

st.divider()

# ── Ranking by attribute ───────────────────────────────────────────────────────
st.subheader(T("section_ranking"))

attr_options = {
    "velocidad": "Velocidad",
    "resistencia": "Resistencia",
    "fuerza": "Fuerza",
    "agilidad": "Agilidad",
    "tecnica": "Técnica",
}
selected_attr = st.selectbox(
    T("select_attribute"),
    list(attr_options.keys()),
    format_func=lambda k: attr_options[k],
    key="dash_rank_attr",
)

top15 = df.nlargest(15, selected_attr)[["nombre", selected_attr]].reset_index(drop=True)
fig_bar = px.bar(
    top15,
    x=selected_attr,
    y="nombre",
    orientation="h",
    color=selected_attr,
    color_continuous_scale="Greens",
    text=selected_attr,
    template="plotly_dark",
    labels={"nombre": T("player_name"), selected_attr: attr_options[selected_attr]},
    title=f"{T('top15_title')} {attr_options[selected_attr]}",
)
fig_bar.update_layout(
    paper_bgcolor="#0e1117",
    plot_bgcolor="#161a23",
    yaxis={"categoryorder": "total ascending"},
    coloraxis_showscale=False,
    margin=dict(l=20, r=20, t=40, b=20),
    height=420,
)
fig_bar.update_traces(textposition="outside")
st.plotly_chart(fig_bar, use_container_width=True)

st.divider()

# ── Jugador del Día ────────────────────────────────────────────────────────────
st.subheader(T("section_player_of_day"))

random.seed(datetime.date.today().toordinal())
daily_player = df.sample(1, random_state=datetime.date.today().toordinal()).iloc[0]

col_info, col_radar = st.columns([1, 2])
with col_info:
    st.markdown(
        f"""
        <div class="card">
            <h3 style="color:#00a652; margin-top:0;">{daily_player['nombre']}</h3>
            <p><b>{T('player_position')}:</b> {daily_player['posicion']}</p>
            <p><b>{T('player_era')}:</b> {daily_player['era']}</p>
            <p><b>{T('player_country')}:</b> {daily_player['pais']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_radar:
    radar_attrs = ["velocidad", "resistencia", "fuerza", "agilidad", "tecnica"]
    radar_labels = ["Velocidad", "Resistencia", "Fuerza", "Agilidad", "Técnica"]
    vals = [daily_player[a] for a in radar_attrs]
    vals_closed = vals + [vals[0]]
    labels_closed = radar_labels + [radar_labels[0]]

    fig_radar = go.Figure()
    fig_radar.add_trace(
        go.Scatterpolar(
            r=vals_closed,
            theta=labels_closed,
            fill="toself",
            fillcolor="rgba(0,166,82,0.3)",
            line=dict(color="#00a652", width=2),
            name=daily_player["nombre"],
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
        showlegend=False,
        margin=dict(l=40, r=40, t=40, b=40),
        height=320,
    )
    st.plotly_chart(fig_radar, use_container_width=True)
