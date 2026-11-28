import json
import urllib.request

import pandas as pd
import streamlit as st
from mplsoccer import Pitch

from utils.statsbomb import DEFAULT_COMPETITION, event_locations, fetch_json, matches_table, matches_url, player_passes

st.title("Datos reales: StatsBomb open data")
st.markdown(
    "Mapas de calor y tiros generados con datos reales de eventos, partido por "
    "partido, del Mundial Qatar 2022 publicado en abierto por StatsBomb. Los "
    "datos se descargan a demanda y quedan en cache durante el dia."
)


@st.cache_data(ttl="1d", max_entries=8)
def get_matches(competition_id: int, season_id: int):
    return fetch_json(matches_url(competition_id, season_id))


@st.cache_data(ttl="1d", max_entries=8)
def get_events(match_id: int):
    return fetch_json(f"https://raw.githubusercontent.com/statsbomb/open-data/master/data/events/{match_id}.json")


@st.cache_data(ttl="1d", max_entries=32)
def get_pass_counts(match_id: int) -> pd.DataFrame:
    return player_passes(get_events(match_id))


try:
    matches = get_matches(*DEFAULT_COMPETITION)
except Exception:
    st.warning("No se pudieron descargar los datos de StatsBomb. Verifica tu conexion e intentalo de nuevo.")
    st.stop()

table = matches_table(matches)
match_label = st.selectbox(
    "Partido",
    table.apply(lambda r: f"{r['partido']} ({r['fecha']}, {r['marcador']})", axis=1),
    key="sb_match",
)
match_row = table[table.apply(lambda r: f"{r['partido']} ({r['fecha']}, {r['marcador']})" == match_label, axis=1)].iloc[0]
match_id = int(match_row["match_id"])

pass_counts = get_pass_counts(match_id)
if pass_counts.empty:
    st.warning("No hay datos de eventos para este partido.")
    st.stop()

player = st.selectbox(
    "Jugador",
    pass_counts["jugador"].head(25),
    index=0 if "Lionel Andrés Messi" not in pass_counts["jugador"].head(25).values else
    int(pass_counts["jugador"].head(25).values.tolist().index("Lionel Andrés Messi")),
    key="sb_player",
)
view = st.segmented_control("Vista", ["Mapa de calor de pases", "Tiros y xG"], key="sb_view")

events = get_events(match_id)
if view == "Tiros y xG":
    shots = event_locations(events, "Shot", player)
    if shots.empty:
        st.info(f"{player} no registro tiros en este partido.")
        st.stop()
    pitch = Pitch(pitch_type="statsbomb", line_color="#8b93a7", pitch_color="#0e1117", line_zorder=2)
    fig, ax = pitch.draw(figsize=(11, 7))
    fig.patch.set_facecolor("#0e1117")
    ax.scatter(
        shots["x"], shots["y"],
        s=shots["xg"].clip(lower=0.02) * 1600 + 60,
        c=["#00ff88" if g else "#e63946" for g in shots["es_gol"]],
        alpha=0.85, edgecolors="#fafafa", linewidths=0.8, zorder=3,
    )
    goals = int(shots["es_gol"].sum())
    st.subheader(f"Tiros de {player}: {len(shots)} intentos, {goals} goles")
    st.caption("El tamano de cada punto refleja el xG del tiro; verde = gol.")
    st.pyplot(fig)
else:
    passes = event_locations(events, "Pass", player)
    if passes.empty:
        st.info(f"{player} no registro pases en este partido.")
        st.stop()
    pitch = Pitch(pitch_type="statsbomb", line_color="#8b93a7", pitch_color="#0e1117", line_zorder=2)
    fig, ax = pitch.draw(figsize=(11, 7))
    fig.patch.set_facecolor("#0e1117")
    pitch.kdeplot(passes["x"], passes["y"], ax=ax, fill=True, levels=120, cmap="Greens", thresh=0.02)
    ax.scatter(passes["x"], passes["y"], s=8, color="#fafafa", alpha=0.25, zorder=3)
    st.subheader(f"{len(passes)} pases de {player}")
    st.caption(f"De {pass_counts['pases'].sum()} pases del partido, este jugador participo en {pass_counts[pass_counts['jugador'] == player]['pases'].iloc[0]}.")
    st.pyplot(fig)

st.caption("Datos: StatsBomb Open Data (licencia abierta para uso no comercial).")
