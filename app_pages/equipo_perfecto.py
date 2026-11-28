import pandas as pd
import streamlit as st
from streamlit_echarts import st_echarts

from utils.data import load_players
from utils.engine import FORMATIONS, attribute_bars, pitch_chart, select_team

st.title("Constructor del equipo perfecto")
st.markdown(
    "Elegi formacion, pondera los atributos fisicos y la app arma el mejor once de la "
    "historia con los jugadores disponibles, siguiendo los ideales cientificos de altura "
    "por demarcacion."
)

with st.sidebar:
    st.header("Parametros del equipo")
    formation = st.segmented_control("Formacion", list(FORMATIONS), default="4-3-3", key="formation")
    st.divider()
    st.caption("Pondera cada atributo de 0 a 30")
    weights = {
        "velocidad": st.slider("Velocidad", 0, 30, 10, key="w_vel"),
        "resistencia": st.slider("Resistencia", 0, 30, 10, key="w_res"),
        "fuerza": st.slider("Fuerza", 0, 30, 10, key="w_fue"),
        "agilidad": st.slider("Agilidad", 0, 30, 8, key="w_agi"),
        "altura": st.slider("Altura (ajuste al ideal por demarcacion)", 0, 30, 8, key="w_alt"),
        "tecnica": st.slider("Tecnica", 0, 30, 14, key="w_tec"),
    }
    st.divider()
    eras = st.pills("Epocas", ["1950-1979", "1980-1999", "2000-actual"], selection_mode="multi", key="eras")


def era_matches(era: str, selected: list[str]) -> bool:
    if not selected:
        return True
    decade = era[:4]
    if decade < "1980":
        return "1950-1979" in selected
    if decade < "2000":
        return "1980-1999" in selected
    return "2000-actual" in selected


df = load_players()
if eras:
    df = df[df["era"].apply(lambda e: era_matches(e, eras))]

team = select_team(df, formation, weights)

if team.empty:
    st.warning("No hay jugadores suficientes para esta formacion con los filtros elegidos.")
    st.stop()
if len(team) < 11:
    st.info(f"Solo se pudo completar {len(team)} de 11 demarcaciones con los filtros actuales.")

left, right = st.columns([3, 2])
with left:
    st.altair_chart(pitch_chart(team))
with right:
    st.subheader("Perfil fisico medio del once")
    avg = team[["velocidad", "resistencia", "fuerza", "agilidad", "tecnica", "cond_fisica"]].mean().round(1)
    m1, m2, m3 = st.columns(3)
    m1.metric("Velocidad", avg["velocidad"])
    m2.metric("Resistencia", avg["resistencia"])
    m3.metric("Fuerza", avg["fuerza"])
    m4, m5, m6 = st.columns(3)
    m4.metric("Agilidad", avg["agilidad"])
    m5.metric("Tecnica", avg["tecnica"])
    m6.metric("Condicion fisica", avg["cond_fisica"])

    comparison = pd.DataFrame({
        "atributo": ["Velocidad", "Resistencia", "Fuerza", "Agilidad", "Tecnica"],
        "Equipo": [avg["velocidad"], avg["resistencia"], avg["fuerza"], avg["agilidad"], avg["tecnica"]],
        "Ponderacion elegida": [
            weights["velocidad"] / max(1, sum(weights.values())) * 100,
            weights["resistencia"] / max(1, sum(weights.values())) * 100,
            weights["fuerza"] / max(1, sum(weights.values())) * 100,
            weights["agilidad"] / max(1, sum(weights.values())) * 100,
            weights["tecnica"] / max(1, sum(weights.values())) * 100,
        ],
    })
    st.bar_chart(comparison, x="atributo", y=["Equipo", "Ponderacion elegida"], horizontal=True)
    st.caption("Compara el perfil medio del once con la importancia que diste a cada atributo.")

    radar_option = {
        "backgroundColor": "transparent",
        "radar": {
            "indicator": [{"name": n, "max": 100} for n in
                          ["Velocidad", "Resistencia", "Fuerza", "Agilidad", "Tecnica"]],
            "splitArea": {"show": False},
            "axisName": {"color": "#8b93a7"},
            "splitLine": {"lineStyle": {"color": "#3c4457"}},
        },
        "series": [{
            "type": "radar",
            "data": [{
                "value": [avg["velocidad"], avg["resistencia"], avg["fuerza"], avg["agilidad"], avg["tecnica"]],
                "name": "Perfil del once",
            }],
            "areaStyle": {"opacity": 0.35},
            "lineStyle": {"color": "#00a652"},
            "itemStyle": {"color": "#00a652"},
            "animationDuration": 1500,
        }],
    }
    st_echarts(radar_option, height="320px", key="team_radar")

st.subheader("El once ideal, jugador por jugador")
show_cols = ["nombre", "pais", "era", "demarcacion", "altura_cm", "velocidad", "resistencia",
             "fuerza", "agilidad", "tecnica", "altura_ajuste", "cond_fisica", "puntuacion"]
st.dataframe(
    team[show_cols],
    hide_index=True,
    column_config={
        "altura_cm": st.column_config.NumberColumn("Altura (cm)"),
        "velocidad": st.column_config.ProgressColumn("Velocidad", min_value=0, max_value=100),
        "resistencia": st.column_config.ProgressColumn("Resistencia", min_value=0, max_value=100),
        "fuerza": st.column_config.ProgressColumn("Fuerza", min_value=0, max_value=100),
        "agilidad": st.column_config.ProgressColumn("Agilidad", min_value=0, max_value=100),
        "tecnica": st.column_config.ProgressColumn("Tecnica", min_value=0, max_value=100),
        "altura_ajuste": st.column_config.ProgressColumn(
            "Ajuste de altura", min_value=0, max_value=100, help="Cercania al ideal cientifico de la demarcacion"
        ),
        "cond_fisica": st.column_config.ProgressColumn("Condicion fisica", min_value=0, max_value=100),
        "puntuacion": st.column_config.ProgressColumn("Puntuacion", min_value=0, max_value=100),
    },
)

st.subheader("Ficha de un jugador del once")
picked = st.selectbox("Jugador", team["nombre"], key="picked_player")
row = team[team["nombre"] == picked].iloc[0]
c1, c2 = st.columns([1, 2])
with c1:
    with st.container(border=True):
        st.markdown(f"**{row['nombre']}**")
        st.caption(f"{row['pais']} - {row['era']}")
        st.write(f"Demarcacion: {row['demarcacion']}")
        st.write(f"Altura: {row['altura_cm']} cm")
        st.write(f"Puntuacion: {row['puntuacion']}")
with c2:
    st.altair_chart(attribute_bars(row))
