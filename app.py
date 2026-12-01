import streamlit as st

from utils.styles import inject_css

st.set_page_config(
    page_title="Ciencia del Futbolista Pro",
    page_icon=":material/sports_soccer:",
    layout="wide",
)

inject_css()

page = st.navigation(
    [
        st.Page("app_pages/dashboard.py", title="Dashboard", icon=":material/dashboard:"),
        st.Page("app_pages/equipo_perfecto.py", title="Equipo perfecto", icon=":material/sports_soccer:"),
        st.Page("app_pages/ciencia.py", title="Ciencia del futbolista", icon=":material/science:"),
        st.Page("app_pages/jugadores.py", title="Base de jugadores", icon=":material/groups:"),
        st.Page("app_pages/duelo.py", title="Duelo de leyendas", icon=":material/swords:"),
        st.Page("app_pages/datos_reales.py", title="Datos reales StatsBomb", icon=":material/database:"),
        st.Page("app_pages/mi_equipo.py", title="Mi Equipo", icon=":material/group_add:"),
        st.Page("app_pages/plan_mejora.py", title="Plan de Mejora", icon=":material/fitness_center:"),
        st.Page("app_pages/ia_predictiva.py", title="IA Predictiva", icon=":material/smart_toy:"),
        st.Page("app_pages/ia_tiempo_real.py", title="Partido en Vivo", icon=":material/timer:"),
        st.Page("app_pages/ia_balon_parado.py", title="Balón Parado", icon=":material/sports:"),
        st.Page("app_pages/ia_carga_trabajo.py", title="Carga & Lesiones", icon=":material/health_and_safety:"),
        st.Page("app_pages/entrenamiento_mental.py", title="Entrenamiento Mental", icon=":material/psychology:"),
    ]
)

page.run()
