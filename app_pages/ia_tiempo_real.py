"""IA Tiempo Real — Análisis de Partido en Tiempo Real, Primera División Chile 2026."""
import math
import plotly.graph_objects as go
import streamlit as st

from utils.data_chile import JUGADORES_CHILE, EQUIPOS_CHILE
from utils.styles import inject_css

inject_css()

# ── Fatigue rates per position (% per minute, Bangsbo 2006, Mohr 2003) ────────
# Higher rate = position accumulates fatigue faster
FATIGUE_RATE = {
    "Portero":                  0.30,
    "Defensa Central":          0.50,
    "Lateral Derecho":          0.70,
    "Lateral Izquierdo":        0.70,
    "Mediocampista Defensivo":  0.75,
    "Mediocampista Central":    0.80,
    "Mediocampista Ofensivo":   0.85,
    "Extremo Derecho":          0.90,
    "Extremo Izquierdo":        0.90,
    "Delantero Centro":         0.75,
    "Segundo Delantero":        0.80,
}

FORMATIONS_11 = {
    "4-4-2":   ["Portero", "Lateral Derecho", "Defensa Central", "Defensa Central", "Lateral Izquierdo",
                "Mediocampista Defensivo", "Mediocampista Central", "Mediocampista Central", "Mediocampista Defensivo",
                "Delantero Centro", "Delantero Centro"],
    "4-3-3":   ["Portero", "Lateral Derecho", "Defensa Central", "Defensa Central", "Lateral Izquierdo",
                "Mediocampista Defensivo", "Mediocampista Central", "Mediocampista Ofensivo",
                "Extremo Derecho", "Delantero Centro", "Extremo Izquierdo"],
    "3-5-2":   ["Portero", "Defensa Central", "Defensa Central", "Defensa Central",
                "Lateral Derecho", "Mediocampista Defensivo", "Mediocampista Central",
                "Mediocampista Ofensivo", "Lateral Izquierdo",
                "Delantero Centro", "Segundo Delantero"],
    "4-2-3-1": ["Portero", "Lateral Derecho", "Defensa Central", "Defensa Central", "Lateral Izquierdo",
                "Mediocampista Defensivo", "Mediocampista Defensivo",
                "Extremo Derecho", "Mediocampista Ofensivo", "Extremo Izquierdo",
                "Delantero Centro"],
    "5-3-2":   ["Portero", "Lateral Derecho", "Defensa Central", "Defensa Central", "Defensa Central", "Lateral Izquierdo",
                "Mediocampista Defensivo", "Mediocampista Central", "Mediocampista Defensivo",
                "Delantero Centro", "Segundo Delantero"],
    "3-4-3":   ["Portero", "Defensa Central", "Defensa Central", "Defensa Central",
                "Lateral Derecho", "Mediocampista Central", "Mediocampista Ofensivo", "Lateral Izquierdo",
                "Extremo Derecho", "Delantero Centro", "Extremo Izquierdo"],
}

SUBSTITUTION_SUGGESTIONS = {
    "Extremo Derecho":          "Extremo derecho con alta carga — sustituir por extremo fresco",
    "Extremo Izquierdo":        "Extremo izquierdo con alta carga — sustituir por extremo fresco",
    "Mediocampista Ofensivo":   "Mediocampista ofensivo fatigado — sustituir para mantener presión",
    "Mediocampista Central":    "Mediocampista central agotado — clave en recuperación",
    "Mediocampista Defensivo":  "Volante defensivo fatigado — riesgo de dejar espacios",
    "Lateral Derecho":          "Lateral derecho cansado — vulnerable a contras",
    "Lateral Izquierdo":        "Lateral izquierdo cansado — vulnerable a contras",
    "Delantero Centro":         "Delantero centro sin frescura — reemplazar para presión alta",
    "Segundo Delantero":        "Segundo delantero agotado — movimientos menos efectivos",
    "Defensa Central":          "Defensa central fatigado — riesgo defensivo elevado",
    "Portero":                  "Portero con fatiga alta — considerar revisar protocolo médico",
}


def get_starters(team: str, formation: str) -> tuple[list[dict], bool]:
    """Select 11 starters matching the formation's positional needs.

    Returns (starters, has_gaps) where has_gaps is True when any slot was
    filled with a positional fallback rather than an exact match.
    """
    players = [p for p in JUGADORES_CHILE if p["equipo"] == team]
    positions_needed = FORMATIONS_11.get(formation, FORMATIONS_11["4-4-2"])
    used_indices = set()
    starters = []
    has_gaps = False
    for pos in positions_needed:
        # Find best available player for this slot
        best = None
        best_score = -1
        for i, p in enumerate(players):
            if i in used_indices:
                continue
            if p["posicion"] == pos:
                score = p["velocidad"] + p["resistencia"] + p["fuerza"]
                if score > best_score:
                    best_score = score
                    best = (i, p)
        if best:
            used_indices.add(best[0])
            starters.append(best[1])
        else:
            # Fallback: first unused player regardless of position
            has_gaps = True
            for i, p in enumerate(players):
                if i not in used_indices:
                    used_indices.add(i)
                    starters.append(p)
                    break
    return starters[:11], has_gaps


def compute_fatigue(starters: list[dict], minute: int) -> list[float]:
    """Compute fatigue % for each starter at a given minute.

    Uses an asymptotic model (Bangsbo 2006, Mohr 2003) so that fatigue
    approaches a position-specific ceiling rather than growing unboundedly.
    Critical periods (30-45, 75-90 min) accelerate approach to that ceiling.

    Formula: fatigue = ceiling * (1 - exp(-k * minute))
    where k is derived from base_rate and resistance, and ceiling is scaled
    by period factor during critical stretches.
    """
    fatigues = []
    for p in starters:
        base_rate = FATIGUE_RATE.get(p["posicion"], 0.70)
        # Resistance attribute reduces how fast fatigue accumulates (k)
        # resistencia 50 → k unchanged; 80 → k reduced by 15%; 20 → k raised 15%
        resist_factor = 1.0 - (p["resistencia"] - 50) / 200.0  # range ~0.75–1.25
        k = base_rate * resist_factor / 90.0  # normalised to 90 minutes

        # Critical period: accelerate k during high-intensity windows so fatigue
        # rises faster but stays bounded by the asymptotic ceiling (no linear blowup).
        if 30 <= minute <= 45:
            k_mult = 1.25
        elif 75 <= minute <= 90:
            k_mult = 1.40
        else:
            k_mult = 1.0

        # Asymptotic ceiling for the position (extremos never fully flat before 90)
        ceiling = 100.0
        fatigue = ceiling * (1.0 - math.exp(-k * k_mult * minute))
        fatigues.append(min(fatigue, 100.0))
    return fatigues


def fatigue_color(val: float) -> str:
    if val < 40:
        return "#00a652"
    if val < 65:
        return "#f0c040"
    return "#ff4a4a"


# ── Page ──────────────────────────────────────────────────────────────────────

st.markdown(
    '<h1 style="color:#00a652;">⏱️ Análisis de Partido en Tiempo Real</h1>',
    unsafe_allow_html=True,
)
st.markdown("Simulación de fatiga y toma de decisiones tácticas durante el partido.")

col1, col2 = st.columns(2)
with col1:
    home_team = st.selectbox("🏠 Equipo local", EQUIPOS_CHILE, key="rt_home")
    home_form = st.selectbox("Formación local", list(FORMATIONS_11.keys()), key="rt_home_form")
with col2:
    away_options = [t for t in EQUIPOS_CHILE if t != home_team]
    away_team = st.selectbox("✈️ Equipo visitante", away_options, key="rt_away")
    away_form = st.selectbox("Formación visitante", list(FORMATIONS_11.keys()), key="rt_away_form")

st.markdown("---")
minute = st.slider("⏱️ Minuto del partido", 0, 90, 45, key="rt_minute")

# Critical period banner
in_critical = (30 <= minute <= 45) or (75 <= minute <= 90)
if in_critical:
    period_label = "Primer tiempo (30-45 min)" if minute <= 45 else "Segundo tiempo (75-90 min)"
    st.warning(f"⚠️ **Período crítico: {period_label}** — Mayor acumulación de fatiga y riesgo de lesiones (Mohr et al., 2003)")

home_starters, home_gaps = get_starters(home_team, home_form)
away_starters, away_gaps = get_starters(away_team, away_form)

home_count = len([p for p in JUGADORES_CHILE if p["equipo"] == home_team])
away_count = len([p for p in JUGADORES_CHILE if p["equipo"] == away_team])
if home_count < 11:
    st.warning(
        f"⚠️ **{home_team}** tiene solo {home_count} jugadores registrados. "
        "Algunas posiciones del XI pueden no coincidir exactamente con la formación."
    )
elif home_gaps:
    st.warning(
        f"⚠️ **{home_team}**: algunas posiciones de la formación {home_form} no tienen "
        "cobertura exacta en la plantilla; se han asignado jugadores por disponibilidad."
    )
if away_count < 11:
    st.warning(
        f"⚠️ **{away_team}** tiene solo {away_count} jugadores registrados. "
        "Algunas posiciones del XI pueden no coincidir exactamente con la formación."
    )
elif away_gaps:
    st.warning(
        f"⚠️ **{away_team}**: algunas posiciones de la formación {away_form} no tienen "
        "cobertura exacta en la plantilla; se han asignado jugadores por disponibilidad."
    )

home_fatigues = compute_fatigue(home_starters, minute)
away_fatigues = compute_fatigue(away_starters, minute)

for team_label, starters, fatigues, form in [
    (home_team, home_starters, home_fatigues, home_form),
    (away_team, away_starters, away_fatigues, away_form),
]:
    st.markdown(f"### {team_label} — {form}")
    names = [p["nombre"] for p in starters]
    positions = [p["posicion"] for p in starters]
    colors = [fatigue_color(f) for f in fatigues]

    fig = go.Figure(go.Bar(
        x=names,
        y=fatigues,
        marker_color=colors,
        text=[f"{f:.0f}%" for f in fatigues],
        textposition="outside",
        customdata=positions,
        hovertemplate="<b>%{x}</b><br>Posición: %{customdata}<br>Fatiga: %{y:.1f}%<extra></extra>",
    ))
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0e1117",
        plot_bgcolor="#161a23",
        yaxis={"range": [0, 110], "title": "Fatiga (%)"},
        xaxis={"tickangle": -30},
        font={"color": "#fafafa"},
        height=350,
        showlegend=False,
        margin={"t": 20, "b": 80},
    )
    st.plotly_chart(fig, use_container_width=True)

    # Substitution recommendations for top-3 most fatigued in critical periods
    if in_critical:
        sorted_fatigue = sorted(zip(fatigues, starters), key=lambda x: x[0], reverse=True)
        top3 = sorted_fatigue[:3]
        st.error(
            "🔴 **Recomendaciones de sustitución urgente:**\n\n" +
            "\n".join(
                f"- **{p['nombre']}** ({p['posicion']}, fatiga {f:.0f}%): "
                f"{SUBSTITUTION_SUGGESTIONS.get(p['posicion'], 'Considerar sustitución')}"
                for f, p in top3
            )
        )

# Automatic tactical recommendations
st.markdown("---")
st.subheader("🧠 Recomendaciones Tácticas Automáticas")

recs = []
avg_home_fatigue = sum(home_fatigues) / len(home_fatigues) if home_fatigues else 0

if minute >= 75:
    recs.append("🛡️ **Cambiar a 5-4-1 defensivo** — proteger el resultado en el tramo final")
    recs.append("⬇️ **Bajar línea defensiva** para reducir espacio a espaldas")
elif minute >= 60:
    recs.append("🔄 **Realizar 2-3 sustituciones** — refrescar piernas clave antes del sprint final")
    if avg_home_fatigue > 50:
        recs.append("⚡ **Reducir presión alta** — el equipo muestra fatiga considerable")
elif minute >= 45:
    recs.append("📊 **Ajustar presión post-descanso** — aprovechar frescura para presionar alto")
elif minute >= 30:
    recs.append("⚠️ **Monitorear extremos** — mayor desgaste en este período crítico (Mohr 2003)")
else:
    recs.append("✅ **Período temprano** — mantener plan táctico inicial")

critical_players = [(f, p) for f, p in zip(home_fatigues, home_starters) if f > 65]
for f, p in critical_players[:2]:
    recs.append(f"🔴 **{p['nombre']}** ({p['posicion']}) — fatiga crítica {f:.0f}%, sustituir pronto")

if not critical_players:
    recs.append(f"✅ **{home_team}** — ningún jugador en zona crítica de fatiga")

for rec in recs:
    st.info(rec)
