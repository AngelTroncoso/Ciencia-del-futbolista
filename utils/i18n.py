"""Simple translation dictionary for Español / English."""
import streamlit as st

TRANSLATIONS: dict[str, dict[str, str]] = {
    # ── Dashboard ──────────────────────────────────────────────────────────
    "dashboard_title": {"es": "⚽ Ciencia del Futbolista Pro", "en": "⚽ Football Scientist Pro"},
    "dashboard_subtitle": {
        "es": "Analítica de fútbol profesional para entrenadores y analistas",
        "en": "Professional football analytics for coaches and analysts",
    },
    "kpi_total_players": {"es": "Jugadores en BD", "en": "Players in DB"},
    "kpi_positions": {"es": "Posiciones cubiertas", "en": "Positions covered"},
    "kpi_formations": {"es": "Formaciones disponibles", "en": "Formations available"},
    "kpi_references": {"es": "Referencias científicas", "en": "Scientific references"},
    "section_distribution": {"es": "Distribución de atributos", "en": "Attribute distribution"},
    "section_ranking": {"es": "Ranking por atributo", "en": "Ranking by attribute"},
    "section_player_of_day": {"es": "Jugador del Día", "en": "Player of the Day"},
    "select_attribute": {"es": "Selecciona atributo", "en": "Select attribute"},
    "top15_title": {"es": "Top 15 jugadores por", "en": "Top 15 players by"},
    "player_name": {"es": "Jugador", "en": "Player"},
    "player_position": {"es": "Posición", "en": "Position"},
    "player_era": {"es": "Era", "en": "Era"},
    "player_country": {"es": "País", "en": "Country"},
    "lang_selector": {"es": "🌐 Idioma", "en": "🌐 Language"},

    # ── Mi Equipo ──────────────────────────────────────────────────────────
    "mi_equipo_title": {"es": "Mi Equipo", "en": "My Team"},
    "mi_equipo_subtitle": {
        "es": "Sube el CSV de tu equipo para analizar perfiles físicos y detectar brechas respecto al ideal científico.",
        "en": "Upload your team CSV to analyse physical profiles and detect gaps vs. the scientific ideal.",
    },
    "download_template": {"es": "Descargar plantilla CSV", "en": "Download CSV template"},
    "upload_csv": {"es": "Sube tu CSV de equipo", "en": "Upload your team CSV"},
    "team_table_title": {"es": "Tabla del equipo", "en": "Team table"},
    "gaps_title": {"es": "Brechas respecto al perfil ideal", "en": "Gaps vs. ideal profile"},
    "team_radar_title": {"es": "Radar del equipo (promedio) vs. ideal", "en": "Team radar (average) vs. ideal"},
    "positions_reinforce": {"es": "Posiciones que necesitan refuerzo", "en": "Positions needing reinforcement"},
    "export_pdf": {"es": "Exportar informe PDF", "en": "Export PDF report"},
    "team_name_label": {"es": "Nombre del equipo", "en": "Team name"},
    "invalid_csv": {
        "es": "El CSV no tiene las columnas requeridas. Descarga la plantilla como referencia.",
        "en": "The CSV is missing required columns. Download the template for reference.",
    },
    "col_nombre": {"es": "nombre", "en": "name"},
    "col_posicion": {"es": "posicion", "en": "position"},
    "col_velocidad": {"es": "velocidad", "en": "speed"},
    "col_resistencia": {"es": "resistencia", "en": "endurance"},
    "col_fuerza": {"es": "fuerza", "en": "strength"},
    "col_agilidad": {"es": "agilidad", "en": "agility"},
    "col_tecnica": {"es": "tecnica", "en": "technique"},
    "gap_attribute": {"es": "Atributo", "en": "Attribute"},
    "gap_current": {"es": "Actual", "en": "Current"},
    "gap_ideal": {"es": "Ideal", "en": "Ideal"},
    "gap_deficit": {"es": "Déficit", "en": "Deficit"},

    # ── Plan de Mejora ─────────────────────────────────────────────────────
    "plan_title": {"es": "Plan de Mejora", "en": "Improvement Plan"},
    "plan_subtitle": {
        "es": "Recomendaciones de ejercicios personalizados para corregir déficits físicos.",
        "en": "Personalised exercise recommendations to fix physical deficits.",
    },
    "tab_legendary": {"es": "Jugadores legendarios", "en": "Legendary players"},
    "tab_my_team": {"es": "Mi equipo", "en": "My team"},
    "select_player": {"es": "Selecciona jugador", "en": "Select player"},
    "exercise_table_title": {"es": "Tabla de ejercicios recomendados", "en": "Recommended exercises"},
    "exercise_name": {"es": "Ejercicio", "en": "Exercise"},
    "exercise_goal": {"es": "Objetivo", "en": "Goal"},
    "exercise_desc": {"es": "Descripción", "en": "Description"},
    "radar_current": {"es": "Actual", "en": "Current"},
    "radar_ideal": {"es": "Ideal", "en": "Ideal"},
    "no_deficits": {
        "es": "¡Este jugador supera el perfil ideal en todos los atributos!",
        "en": "This player exceeds the ideal profile on all attributes!",
    },
    "upload_csv_plan": {"es": "Sube el CSV de tu equipo", "en": "Upload your team CSV"},

    # ── Ciencia (enhanced) ─────────────────────────────────────────────────
    "section_heatmaps": {"es": "Mapas de calor tácticos por posición", "en": "Tactical heatmaps by position"},
    "select_position_hm": {"es": "Selecciona posición", "en": "Select position"},
    "section_compare_pos": {"es": "Comparar posiciones", "en": "Compare positions"},
    "position_a": {"es": "Posición A", "en": "Position A"},
    "position_b": {"es": "Posición B", "en": "Position B"},
    "key_metrics_title": {"es": "Métricas clave", "en": "Key metrics"},

    # ── Duelo ──────────────────────────────────────────────────────────────
    "third_player_label": {"es": "Tercer jugador (opcional)", "en": "Third player (optional)"},
    "none_option": {"es": "(Ninguno)", "en": "(None)"},

    # ── Generic ───────────────────────────────────────────────────────────
    "attribute": {"es": "Atributo", "en": "Attribute"},
    "value": {"es": "Valor", "en": "Value"},
    "position": {"es": "Posición", "en": "Position"},
    "name": {"es": "Nombre", "en": "Name"},
    "date": {"es": "Fecha", "en": "Date"},
}


def T(key: str) -> str:
    """Return the translation for *key* in the current session language."""
    lang = st.session_state.get("lang", "Español")
    code = "en" if lang == "English" else "es"
    entry = TRANSLATIONS.get(key)
    if entry is None:
        return key
    return entry.get(code, entry.get("es", key))
