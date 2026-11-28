import streamlit as st

st.set_page_config(
    page_title="Equipo perfecto",
    page_icon=":material/sports_soccer:",
    layout="wide",
)

page = st.navigation(
    [
        st.Page("app_pages/equipo_perfecto.py", title="Equipo perfecto", icon=":material/sports_soccer:"),
        st.Page("app_pages/ciencia.py", title="Ciencia del futbolista", icon=":material/science:"),
        st.Page("app_pages/jugadores.py", title="Base de jugadores", icon=":material/groups:"),
        st.Page("app_pages/duelo.py", title="Duelo de leyendas", icon=":material/swords:"),
        st.Page("app_pages/datos_reales.py", title="Datos reales StatsBomb", icon=":material/database:"),
    ]
)

page.run()
