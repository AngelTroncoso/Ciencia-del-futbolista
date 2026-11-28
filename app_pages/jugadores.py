import folium
import streamlit as st
from streamlit_folium import st_folium

from utils.data import load_players
from utils.engine import ATTRS, attribute_bars, physical_score
from utils.geo import COUNTRY_COORDS

st.title("Base de jugadores legendarios")
st.markdown(
    "Atributos fisicos y tecnicos estimados de grandes jugadores de la historia. "
    "Los ratings son aproximaciones basadas en rasgos documentados, no mediciones de laboratorio."
)

df = load_players()

with st.sidebar:
    st.header("Filtros")
    positions = sorted(df["posicion"].unique())
    pos_filter = st.pills("Posiciones", positions, selection_mode="multi", key="pos_filter")
    min_height, max_height = int(df["altura_cm"].min()), int(df["altura_cm"].max())
    height_range = st.slider(
        "Rango de altura (cm)", min_height, max_height, (min_height, max_height), key="height_range",
    )
    sort_by = st.selectbox("Ordenar por", ATTRS + ["cond_fisica", "altura_cm"], key="sort_by")


def pos_matches(pos: str, selected: list[str]) -> bool:
    return not selected or pos in selected


filtered = df[
    df["posicion"].apply(lambda p: pos_matches(p, pos_filter))
    & df["altura_cm"].between(*height_range)
].sort_values(sort_by, ascending=False)

st.dataframe(
    filtered,
    hide_index=True,
    column_config={
        "nombre": st.column_config.TextColumn("Jugador", pinned=True),
        "pais": st.column_config.TextColumn("Pais"),
        "era": st.column_config.TextColumn("Epoca"),
        "posicion": st.column_config.TextColumn("Posicion"),
        "altura_cm": st.column_config.NumberColumn("Altura (cm)"),
        "velocidad": st.column_config.ProgressColumn("Velocidad", min_value=0, max_value=100),
        "resistencia": st.column_config.ProgressColumn("Resistencia", min_value=0, max_value=100),
        "fuerza": st.column_config.ProgressColumn("Fuerza", min_value=0, max_value=100),
        "agilidad": st.column_config.ProgressColumn("Agilidad", min_value=0, max_value=100),
        "tecnica": st.column_config.ProgressColumn("Tecnica", min_value=0, max_value=100),
        "cond_fisica": st.column_config.ProgressColumn("Condicion fisica", min_value=0, max_value=100),
    },
)
st.caption(f"{len(filtered)} jugadores de {len(df)}")

if filtered.empty:
    st.info("Ningun jugador cumple los filtros elegidos.")
    st.stop()

st.subheader("Ficha del jugador")
picked = st.selectbox("Jugador", filtered["nombre"], key="explorer_player")
row = filtered[filtered["nombre"] == picked].iloc[0]
c1, c2 = st.columns([1, 2])
with c1:
    with st.container(border=True):
        st.markdown(f"**{row['nombre']}**")
        st.caption(f"{row['pais']} - {row['era']}")
        st.write(f"Posicion principal: {row['posicion']}")
        st.write(f"Altura: {row['altura_cm']} cm")
        st.write(f"Condicion fisica global: {physical_score(row)}")
with c2:
    st.altair_chart(attribute_bars(row))

st.subheader("Mapa de origenes")
st.caption("Cada marcador agrupa a los jugadores legendarios de un pais; el tamano crece con la cantidad.")
map_df = df[df["pais"].isin(COUNTRY_COORDS)]
world_map = folium.Map(location=[45, 8], zoom_start=3, tiles="OpenStreetMap")
for pais, (lat, lon) in COUNTRY_COORDS.items():
    group = df[df["pais"] == pais]
    if group.empty:
        continue
    names_in_country = "<br>".join(group["nombre"].tolist())
    folium.CircleMarker(
        [lat, lon],
        radius=6 + 2 * len(group),
        color="#00a652",
        fill=True,
        fill_color="#00a652",
        fill_opacity=0.85,
        tooltip=f"{pais} ({len(group)})",
        popup=f"<b>{pais}</b><br>{names_in_country}",
    ).add_to(world_map)
st_folium(world_map, height=480, use_container_width=True)
