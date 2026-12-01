"""Improvement Plan — exercise recommendations per player deficit."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.data import load_players
from utils.engine import ATTRS, IDEAL_PROFILE
from utils.i18n import T
from utils.styles import inject_css

inject_css()

# ── Language selector ──────────────────────────────────────────────────────────
if "lang" not in st.session_state:
    st.session_state["lang"] = "Español"

st.sidebar.selectbox(T("lang_selector"), ["Español", "English"], key="lang")

# ── Title ─────────────────────────────────────────────────────────────────────
st.title(T("plan_title"))
st.markdown(T("plan_subtitle"))

# ── Exercise bank ─────────────────────────────────────────────────────────────
EXERCISE_BANK: dict[str, list[dict[str, str]]] = {
    "velocidad": [
        {
            "name": "Sprints 20m con pausa activa",
            "desc": "Series de 8×20m al 95% con 90s descanso. Mejora aceleración y velocidad máxima.",
            "goal": "Aceleración",
        },
        {
            "name": "Ladder drills",
            "desc": "Escalera de coordinación 4×20m variando patrones. Aumenta cadencia de zancada.",
            "goal": "Frecuencia de paso",
        },
        {
            "name": "Resisted sprints",
            "desc": "Sprints con trineo 10% BW, 6×30m. Desarrolla potencia de empuje.",
            "goal": "Potencia explosiva",
        },
    ],
    "resistencia": [
        {
            "name": "Interval running 4×4",
            "desc": "4 series de 4 min al 90-95% FC máx, 3 min recuperación activa. Gold standard para VO2max.",
            "goal": "VO2max",
        },
        {
            "name": "Small-sided games 3v3",
            "desc": "Partidos reducidos 3v3 en campo 20×30m, 4×4min. Estímulo aeróbico específico del fútbol.",
            "goal": "Resistencia específica",
        },
        {
            "name": "Tempo runs",
            "desc": "3×2000m al 75% de ritmo máximo. Base aeróbica y recuperación.",
            "goal": "Base aeróbica",
        },
    ],
    "fuerza": [
        {
            "name": "Sentadilla trasera 4×6",
            "desc": "85% 1RM, descanso 3 min. Fuerza de tren inferior y potencia de salto.",
            "goal": "Fuerza máxima",
        },
        {
            "name": "Hip thrust 4×8",
            "desc": "Foco en glúteos e isquiotibiales. Fundamental para prevención de lesiones y sprint.",
            "goal": "Fuerza posterior",
        },
        {
            "name": "Nordic curl 3×6",
            "desc": "Excéntrico de isquiotibiales. Reduce riesgo de rotura hasta un 51% (Petersen et al. 2011).",
            "goal": "Prevención lesiones",
        },
    ],
    "agilidad": [
        {
            "name": "T-test drill",
            "desc": "Test y entrenamiento de cambio de dirección en T. 5× con recuperación completa.",
            "goal": "Cambio de dirección",
        },
        {
            "name": "Illinois agility run",
            "desc": "Circuito de conos 10× con cronómetro. Integra aceleración, deceleración y giro.",
            "goal": "Agilidad reactiva",
        },
        {
            "name": "Reactive jumps 1-2-3",
            "desc": "Saltos reactivos en escalera con señal visual. Mejora tiempo de reacción neuromuscular.",
            "goal": "Reactividad",
        },
    ],
    "tecnica": [
        {
            "name": "Rondos 4v2",
            "desc": "Posesión en espacio reducido. Mejora toma de decisiones bajo presión y primer toque.",
            "goal": "Juego bajo presión",
        },
        {
            "name": "Wall passing 1000 toques",
            "desc": "Pared a distintas alturas y ángulos, 20 min diarios. Mejora recepción y pase.",
            "goal": "Precisión de pase",
        },
        {
            "name": "Coerver moves circuit",
            "desc": "Circuito de regates 1v1 con conos y oponente. Mejora control en velocidad.",
            "goal": "Control y regate",
        },
    ],
}

# ── Helpers ───────────────────────────────────────────────────────────────────
_POS_MAP = {
    "portero": "GK", "gk": "GK",
    "central": "CB", "cb": "CB",
    "lateral izq": "LB", "lateral izquierdo": "LB", "lb": "LB",
    "lateral der": "RB", "lateral derecho": "RB", "rb": "RB",
    "pivote": "DM", "dm": "DM",
    "centrocampista": "CM", "cm": "CM", "mediocampista": "CM",
    "mediapunta": "AM", "am": "AM",
    "extremo izq": "LW", "extremo izquierdo": "LW", "lw": "LW",
    "extremo der": "RW", "extremo derecho": "RW", "rw": "RW",
    "delantero": "ST", "st": "ST",
}

def _resolve_pos(raw: str) -> str:
    return _POS_MAP.get(str(raw).strip().lower(), str(raw).strip().upper())


def _build_plan_table(player_name: str, pos_key: str, attrs: dict[str, float]) -> pd.DataFrame:
    ideal = IDEAL_PROFILE.get(pos_key, {})
    rows = []
    for attr in ATTRS:
        current = attrs.get(attr, 0)
        id_val = ideal.get(attr, 0)
        deficit = id_val - current
        if deficit > 0:
            exs = EXERCISE_BANK.get(attr, [])
            rows.append({
                T("attribute"): attr.capitalize(),
                T("gap_current"): int(current),
                T("gap_ideal"): id_val,
                T("gap_deficit"): int(deficit),
                f"{T('exercise_name')} 1": exs[0]["name"] if len(exs) > 0 else "-",
                f"{T('exercise_name')} 2": exs[1]["name"] if len(exs) > 1 else "-",
                f"{T('exercise_name')} 3": exs[2]["name"] if len(exs) > 2 else "-",
            })
    return pd.DataFrame(rows)


def _plot_radar(attrs: dict[str, float], ideal: dict[str, float], player_label: str) -> go.Figure:
    labels = ["Velocidad", "Resistencia", "Fuerza", "Agilidad", "Técnica"]
    cur_vals = [attrs.get(a, 0) for a in ATTRS] + [attrs.get(ATTRS[0], 0)]
    id_vals = [ideal.get(a, 0) for a in ATTRS] + [ideal.get(ATTRS[0], 0)]
    labels_c = labels + [labels[0]]
    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=cur_vals, theta=labels_c, fill="toself",
            fillcolor="rgba(0,166,82,0.35)", line=dict(color="#00a652", width=2),
            name=player_label,
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=id_vals, theta=labels_c, fill="toself",
            fillcolor="rgba(240,192,64,0.15)", line=dict(color="#f0c040", width=2, dash="dot"),
            name=T("radar_ideal"),
        )
    )
    fig.update_layout(
        polar=dict(
            bgcolor="#161a23",
            radialaxis=dict(visible=True, range=[0, 100], color="#8b93a7", gridcolor="#2a2f3e"),
            angularaxis=dict(color="#fafafa", gridcolor="#2a2f3e"),
        ),
        paper_bgcolor="#0e1117",
        font=dict(color="#fafafa"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, x=0.5, xanchor="center"),
        margin=dict(l=40, r=40, t=40, b=60),
        height=380,
    )
    return fig


# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_legendary, tab_myteam = st.tabs([T("tab_legendary"), T("tab_my_team")])

# ── Tab 1: Legendary players ──────────────────────────────────────────────────
with tab_legendary:
    db = load_players().sort_values("nombre").reset_index(drop=True)
    sel_name = st.selectbox(T("select_player"), db["nombre"].tolist(), key="plan_legend_sel")
    row = db[db["nombre"] == sel_name].iloc[0]
    pos_key = _resolve_pos(row["posicion"])
    attrs = {a: float(row[a]) for a in ATTRS}
    ideal = IDEAL_PROFILE.get(pos_key, {})

    plan_df = _build_plan_table(sel_name, pos_key, attrs)

    col_r, col_t = st.columns([1, 2])
    with col_r:
        st.plotly_chart(_plot_radar(attrs, ideal, sel_name), use_container_width=True)
    with col_t:
        st.subheader(T("exercise_table_title"))
        if plan_df.empty:
            st.success(T("no_deficits"))
        else:
            st.dataframe(plan_df, hide_index=True, use_container_width=True)

# ── Tab 2: My team ────────────────────────────────────────────────────────────
with tab_myteam:
    REQUIRED_COLS = ["nombre", "posicion", "velocidad", "resistencia", "fuerza", "agilidad", "tecnica"]
    up2 = st.file_uploader(T("upload_csv_plan"), type=["csv"], key="plan_upload")
    if up2 is None:
        st.info("⬆️ " + T("upload_csv_plan"))
    else:
        try:
            my_df = pd.read_csv(up2)
        except Exception as exc:
            st.error(str(exc))
            st.stop()

        missing = [c for c in REQUIRED_COLS if c not in my_df.columns]
        if missing:
            st.error(f"Columnas faltantes: {', '.join(missing)}")
            st.stop()

        for col in ATTRS:
            my_df[col] = pd.to_numeric(my_df[col], errors="coerce").fillna(0)

        sel_my = st.selectbox(T("select_player"), my_df["nombre"].tolist(), key="plan_my_sel")
        my_row = my_df[my_df["nombre"] == sel_my].iloc[0]
        pos_key2 = _resolve_pos(my_row["posicion"])
        attrs2 = {a: float(my_row[a]) for a in ATTRS}
        ideal2 = IDEAL_PROFILE.get(pos_key2, {})

        plan_df2 = _build_plan_table(sel_my, pos_key2, attrs2)

        col_r2, col_t2 = st.columns([1, 2])
        with col_r2:
            st.plotly_chart(_plot_radar(attrs2, ideal2, sel_my), use_container_width=True)
        with col_t2:
            st.subheader(T("exercise_table_title"))
            if plan_df2.empty:
                st.success(T("no_deficits"))
            else:
                st.dataframe(plan_df2, hide_index=True, use_container_width=True)
