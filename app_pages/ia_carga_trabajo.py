"""IA Carga & Lesiones — Gestión de carga y prevención de lesiones, Chile 2026."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.data_chile import JUGADORES_CHILE, EQUIPOS_CHILE
from utils.styles import inject_css

inject_css()

# ── Role recommendation logic (Stolen 2005, Reilly 2000) ─────────────────────

def suggest_role(p: dict) -> str:
    v, a = p["velocidad"], p["agilidad"]
    f, r = p["fuerza"], p["resistencia"]
    po = p["potencia"]
    coord = p["coordinacion"]

    if v >= 78 and a >= 78:
        return "Extremo / Pressing forward"
    if f >= 78 and r >= 78:
        return "Mediocampista defensivo / Pivot"
    if r >= 80 and coord >= 76:
        return "Mediocampista box-to-box"
    if f >= 76 and po >= 76:
        return "Delantero centro / Referencia"
    if coord >= 80 and v >= 72:
        return "Mediocampista ofensivo / Creador"
    if f >= 76 and r >= 74:
        return "Defensa central"
    if v >= 74 and r >= 76:
        return "Lateral atacante"
    return "Rol mixto / Versátil"


def compute_injury_risk(p: dict, acwr: float) -> float:
    """
    Rule-based injury risk (Ekstrand et al., 2011).
    Components: ACWR risk + age factor + fatigue attributes.
    """
    # ACWR component
    if acwr > 1.5 or acwr < 0.8:
        acwr_risk = 40.0
    elif acwr > 1.3:
        acwr_risk = 20.0
    else:
        acwr_risk = 5.0

    # Age factor: >30 raises baseline
    age = p["edad"]
    age_risk = max(0, (age - 28) * 2.5)

    # Low resistencia raises risk
    resist_risk = max(0, (60 - p["resistencia"])) * 0.6

    # Low flexibilidad raises risk
    flex_risk = max(0, (60 - p["flexibilidad"])) * 0.4

    total = acwr_risk + age_risk + resist_risk + flex_risk
    return min(total, 100.0)


# ── Page ──────────────────────────────────────────────────────────────────────

st.markdown(
    '<h1 style="color:#00a652;">💊 Gestión de Carga y Prevención de Lesiones</h1>',
    unsafe_allow_html=True,
)
st.markdown(
    "Monitoreo de carga aguda/crónica (ACWR) y riesgo de lesión para Chile Primera División 2026 "
    "(Ekstrand et al., 2011; Bangsbo, 2006)."
)

team = st.selectbox("Seleccionar equipo", EQUIPOS_CHILE, key="carga_team")
players = [p for p in JUGADORES_CHILE if p["equipo"] == team]

if len(players) < 11:
    st.warning(
        f"⚠️ **{team}** tiene solo {len(players)} jugadores en la base de datos. "
        "Los cálculos de carga y lesión se aplican al plantel disponible."
    )

# ── Squad table ───────────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("📋 Plantel — Perfil Físico")
df = pd.DataFrame(players)
display_cols = ["nombre", "posicion", "edad", "velocidad", "resistencia",
                "fuerza", "agilidad", "potencia", "coordinacion", "flexibilidad", "reaccion"]
st.dataframe(df[display_cols].rename(columns={
    "nombre": "Nombre", "posicion": "Posición", "edad": "Edad",
    "velocidad": "Veloc.", "resistencia": "Resist.", "fuerza": "Fuerza",
    "agilidad": "Agilid.", "potencia": "Potenc.", "coordinacion": "Coord.",
    "flexibilidad": "Flexib.", "reaccion": "Reacc.",
}), use_container_width=True, hide_index=True)

# ── Workload sliders ──────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("⚖️ Carga Semanal — Modelo ACWR")

st.markdown(
    "Ajusta la carga aguda (esta semana) y crónica (promedio 4 semanas) por jugador. "
    "ACWR = Carga aguda / Carga crónica. Zona segura: **0.8–1.3** (Gabbett, 2016)."
)

use_simulation = st.checkbox("Simular cargas automáticamente (basado en posición)", value=False)

acwr_data = {}
if use_simulation:
    # Position-based default loads
    POS_LOAD = {
        "Portero": (380, 400), "Defensa Central": (480, 460),
        "Lateral Derecho": (550, 520), "Lateral Izquierdo": (550, 520),
        "Mediocampista Defensivo": (580, 540), "Mediocampista Central": (600, 570),
        "Mediocampista Ofensivo": (570, 540), "Extremo Derecho": (560, 530),
        "Extremo Izquierdo": (560, 530), "Delantero Centro": (500, 480),
        "Segundo Delantero": (520, 490),
    }
    for p in players:
        acute, chronic = POS_LOAD.get(p["posicion"], (500, 480))
        # Slight variation per player age
        age_mod = (p["edad"] - 27) * 5
        acwr_data[p["nombre"]] = {
            "acute": acute + age_mod,
            "chronic": chronic,
            "acwr": (acute + age_mod) / chronic if chronic > 0 else 1.0,
        }
else:
    cols = st.columns(2)
    for i, p in enumerate(players):
        with cols[i % 2]:
            st.markdown(f"**{p['nombre']}** ({p['posicion']})")
            acute = st.slider(f"Carga aguda — {p['nombre']}", 200, 900, 480, 10,
                              key=f"acute_{p['nombre']}")
            chronic = st.slider(f"Carga crónica — {p['nombre']}", 200, 900, 460, 10,
                                key=f"chronic_{p['nombre']}")
            acwr = acute / chronic if chronic > 0 else 1.0
            acwr_data[p["nombre"]] = {"acute": acute, "chronic": chronic, "acwr": acwr}

# ── ACWR scatter plot ─────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("📊 Dispersión ACWR por Jugador")

names_sorted = list(acwr_data.keys())
acwr_values = [acwr_data[n]["acwr"] for n in names_sorted]

dot_colors = []
for v in acwr_values:
    if 0.8 <= v <= 1.3:
        dot_colors.append("#00a652")
    elif 1.3 < v <= 1.5:
        dot_colors.append("#f0c040")
    else:
        dot_colors.append("#ff4a4a")

fig_scatter = go.Figure()

# Background bands
fig_scatter.add_hrect(y0=0.8, y1=1.3, fillcolor="#00a652", opacity=0.1,
                       annotation_text="Zona segura (0.8–1.3)", annotation_position="right",
                       line_width=0)
fig_scatter.add_hrect(y0=1.3, y1=1.5, fillcolor="#f0c040", opacity=0.12,
                       annotation_text="Precaución (1.3–1.5)", annotation_position="right",
                       line_width=0)
fig_scatter.add_hrect(y0=0, y1=0.8, fillcolor="#ff4a4a", opacity=0.08,
                       annotation_text="Peligro bajo (<0.8)", annotation_position="right",
                       line_width=0)
fig_scatter.add_hrect(y0=1.5, y1=2.5, fillcolor="#ff4a4a", opacity=0.1,
                       annotation_text="Peligro alto (>1.5)", annotation_position="right",
                       line_width=0)

fig_scatter.add_trace(go.Scatter(
    x=names_sorted, y=acwr_values,
    mode="markers+text",
    marker={"color": dot_colors, "size": 14, "line": {"width": 1.5, "color": "#ffffff"}},
    text=[f"{v:.2f}" for v in acwr_values],
    textposition="top center",
    textfont={"color": "#fafafa", "size": 9},
    hovertemplate="<b>%{x}</b><br>ACWR: %{y:.2f}<extra></extra>",
))

fig_scatter.update_layout(
    template="plotly_dark",
    paper_bgcolor="#0e1117",
    plot_bgcolor="#161a23",
    yaxis={"range": [0, max(2.0, max(acwr_values) + 0.2)], "title": "ACWR"},
    xaxis={"tickangle": -40},
    font={"color": "#fafafa"},
    height=430,
    margin={"b": 100},
)
st.plotly_chart(fig_scatter, use_container_width=True)

# ── Injury risk bar chart ─────────────────────────────────────────────────────
st.markdown("---")
st.subheader("🩺 Riesgo de Lesión por Jugador (Ekstrand et al., 2011)")

risks = []
for p in players:
    acwr = acwr_data[p["nombre"]]["acwr"]
    risk = compute_injury_risk(p, acwr)
    risks.append((p["nombre"], p["posicion"], p["edad"], risk))

risks_sorted = sorted(risks, key=lambda x: x[3], reverse=True)
r_names = [r[0] for r in risks_sorted]
r_vals  = [r[3] for r in risks_sorted]
r_colors = ["#ff4a4a" if v > 70 else "#f0c040" if v > 40 else "#00a652" for v in r_vals]

fig_risk = go.Figure(go.Bar(
    x=r_names, y=r_vals,
    marker_color=r_colors,
    text=[f"{v:.0f}%" for v in r_vals],
    textposition="outside",
))
fig_risk.add_hline(y=70, line_dash="dash", line_color="#ff4a4a",
                   annotation_text="Riesgo alto (70%)", annotation_position="right")
fig_risk.add_hline(y=40, line_dash="dash", line_color="#f0c040",
                   annotation_text="Riesgo medio (40%)", annotation_position="right")
fig_risk.update_layout(
    template="plotly_dark",
    paper_bgcolor="#0e1117",
    plot_bgcolor="#161a23",
    yaxis={"range": [0, 110], "title": "Riesgo de lesión (%)"},
    xaxis={"tickangle": -40},
    font={"color": "#fafafa"},
    height=430,
    margin={"b": 100},
)
st.plotly_chart(fig_risk, use_container_width=True)

# ── Role recommendations table ────────────────────────────────────────────────
st.markdown("---")
st.subheader("🎯 Recomendaciones de Rol Óptimo")

role_rows = []
for p in players:
    role_rows.append({
        "Nombre": p["nombre"],
        "Posición actual": p["posicion"],
        "Rol óptimo sugerido": suggest_role(p),
        "Velocidad": p["velocidad"],
        "Fuerza": p["fuerza"],
        "Resistencia": p["resistencia"],
    })

df_roles = pd.DataFrame(role_rows)
st.dataframe(df_roles, use_container_width=True, hide_index=True)

# ── Rest alerts ───────────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("🔴 Alertas de Descanso")

alert_players = [
    (name, pos, age, risk)
    for (name, pos, age, risk) in risks_sorted
    if risk > 70 or acwr_data.get(name, {}).get("acwr", 1.0) > 1.5
]

if alert_players:
    for name, pos, age, risk in alert_players:
        acwr_val = acwr_data.get(name, {}).get("acwr", 1.0)
        days_rest = int(2 + (risk - 70) / 10) if risk > 70 else 2
        st.error(
            f"🔴 **{name}** ({pos}, {age} años) — Riesgo: {risk:.0f}% | ACWR: {acwr_val:.2f} → "
            f"**Descanso recomendado: {days_rest} días**"
        )
else:
    st.success("✅ Ningún jugador supera el umbral de alerta en este momento.")
