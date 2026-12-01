"""IA Predictiva — Modelos Predictivos Tácticos para Chile Primera División 2026."""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from utils.data_chile import JUGADORES_CHILE, EQUIPOS_CHILE
from utils.styles import inject_css

inject_css()

# ── Constants ─────────────────────────────────────────────────────────────────

FORMATIONS = {
    "4-4-2":   {"Portero": 1, "Defensa": 4, "Mediocampista": 4, "Delantero": 2},
    "4-3-3":   {"Portero": 1, "Defensa": 4, "Mediocampista": 3, "Delantero": 3},
    "3-5-2":   {"Portero": 1, "Defensa": 3, "Mediocampista": 5, "Delantero": 2},
    "4-2-3-1": {"Portero": 1, "Defensa": 4, "Mediocampista": 5, "Delantero": 1},
    "5-3-2":   {"Portero": 1, "Defensa": 5, "Mediocampista": 3, "Delantero": 2},
    "3-4-3":   {"Portero": 1, "Defensa": 3, "Mediocampista": 4, "Delantero": 3},
}

POSITION_LINE = {
    "Portero": "Portero",
    "Defensa Central": "Defensa",
    "Lateral Derecho": "Defensa",
    "Lateral Izquierdo": "Defensa",
    "Mediocampista Defensivo": "Mediocampista",
    "Mediocampista Central": "Mediocampista",
    "Mediocampista Ofensivo": "Mediocampista",
    "Extremo Derecho": "Delantero",
    "Extremo Izquierdo": "Delantero",
    "Delantero Centro": "Delantero",
    "Segundo Delantero": "Delantero",
}

# Counter-attack advantage matrix: how much formation A benefits in counter vs B
# Higher = formation A is better at counter-attacking formation B
COUNTER_MATRIX = {
    ("4-3-3",   "4-5-1"):  85, ("4-3-3",   "5-3-2"):  78, ("4-3-3",   "4-4-2"):  65,
    ("4-3-3",   "4-2-3-1"): 60,("4-3-3",   "3-5-2"):  72, ("4-3-3",   "3-4-3"):  55,
    ("4-4-2",   "4-3-3"):  62, ("4-4-2",   "3-5-2"):  68, ("4-4-2",   "4-2-3-1"): 58,
    ("4-4-2",   "5-3-2"):  72, ("4-4-2",   "3-4-3"):  60, ("4-4-2",   "4-4-2"):  50,
    ("3-5-2",   "4-3-3"):  70, ("3-5-2",   "4-4-2"):  65, ("3-5-2",   "4-2-3-1"): 63,
    ("3-5-2",   "5-3-2"):  60, ("3-5-2",   "3-4-3"):  55, ("3-5-2",   "3-5-2"):  50,
    ("4-2-3-1", "4-4-2"):  68, ("4-2-3-1", "4-3-3"):  60, ("4-2-3-1", "5-3-2"):  74,
    ("4-2-3-1", "3-5-2"):  65, ("4-2-3-1", "3-4-3"):  58, ("4-2-3-1", "4-2-3-1"): 50,
    ("5-3-2",   "4-3-3"):  75, ("5-3-2",   "4-4-2"):  65, ("5-3-2",   "3-5-2"):  58,
    ("5-3-2",   "4-2-3-1"): 62,("5-3-2",   "3-4-3"):  70, ("5-3-2",   "5-3-2"):  50,
    ("3-4-3",   "5-3-2"):  80, ("3-4-3",   "4-4-2"):  70, ("3-4-3",   "4-3-3"):  58,
    ("3-4-3",   "3-5-2"):  65, ("3-4-3",   "4-2-3-1"): 62,("3-4-3",   "3-4-3"):  50,
}

# Tactical advantage per own_formation vs rival_formation (higher = better for own)
TACTICAL_MATRIX = {
    "4-4-2":   {"4-4-2": 50, "4-3-3": 58, "3-5-2": 62, "4-2-3-1": 55, "5-3-2": 65, "3-4-3": 60},
    "4-3-3":   {"4-4-2": 65, "4-3-3": 50, "3-5-2": 70, "4-2-3-1": 60, "5-3-2": 72, "3-4-3": 55},
    "3-5-2":   {"4-4-2": 60, "4-3-3": 55, "3-5-2": 50, "4-2-3-1": 65, "5-3-2": 58, "3-4-3": 62},
    "4-2-3-1": {"4-4-2": 62, "4-3-3": 58, "3-5-2": 60, "4-2-3-1": 50, "5-3-2": 68, "3-4-3": 55},
    "5-3-2":   {"4-4-2": 55, "4-3-3": 62, "3-5-2": 68, "4-2-3-1": 60, "5-3-2": 50, "3-4-3": 70},
    "3-4-3":   {"4-4-2": 70, "4-3-3": 62, "3-5-2": 65, "4-2-3-1": 58, "5-3-2": 75, "3-4-3": 50},
}

# Approximate (x, y) pitch positions for formations — y=0 is own goal, y=100 is opponent goal
FORMATION_POSITIONS = {
    "4-4-2": [
        ("POR", 50, 5),
        ("LD",  85, 25), ("DC1", 60, 20), ("DC2", 40, 20), ("LI", 15, 25),
        ("MCD", 75, 50), ("MC1", 55, 50), ("MC2", 45, 50), ("MCI", 25, 50),
        ("DEL1", 65, 78), ("DEL2", 35, 78),
    ],
    "4-3-3": [
        ("POR", 50, 5),
        ("LD",  85, 25), ("DC1", 60, 20), ("DC2", 40, 20), ("LI", 15, 25),
        ("MCD", 70, 48), ("MC",  50, 48), ("MCO", 30, 48),
        ("EXD", 80, 75), ("DC",  50, 82), ("EXI", 20, 75),
    ],
    "3-5-2": [
        ("POR", 50, 5),
        ("DC1", 70, 22), ("DC2", 50, 18), ("DC3", 30, 22),
        ("LD",  85, 48), ("MCD", 68, 46), ("MC",  50, 44), ("MCO", 32, 46), ("LI", 15, 48),
        ("DEL1", 65, 78), ("DEL2", 35, 78),
    ],
    "4-2-3-1": [
        ("POR", 50, 5),
        ("LD",  85, 25), ("DC1", 60, 20), ("DC2", 40, 20), ("LI", 15, 25),
        ("MCD1", 65, 42), ("MCD2", 35, 42),
        ("EXD", 80, 62), ("MCO", 50, 62), ("EXI", 20, 62),
        ("DC",  50, 82),
    ],
    "5-3-2": [
        ("POR", 50, 5),
        ("LD",  90, 28), ("DC1", 70, 22), ("DC2", 50, 18), ("DC3", 30, 22), ("LI", 10, 28),
        ("MC1", 68, 48), ("MC2", 50, 48), ("MC3", 32, 48),
        ("DEL1", 65, 78), ("DEL2", 35, 78),
    ],
    "3-4-3": [
        ("POR", 50, 5),
        ("DC1", 70, 20), ("DC2", 50, 16), ("DC3", 30, 20),
        ("LD",  82, 44), ("MC1", 60, 44), ("MC2", 40, 44), ("LI", 18, 44),
        ("EXD", 80, 75), ("DC",  50, 82), ("EXI", 20, 75),
    ],
}


def get_team_players(team: str) -> list[dict]:
    return [p for p in JUGADORES_CHILE if p["equipo"] == team]


def infer_formation(players: list[dict]) -> str:
    """Infer most likely formation based on positional composition."""
    line_counts = {"Defensa": 0, "Mediocampista": 0, "Delantero": 0}
    for p in players:
        line = POSITION_LINE.get(p["posicion"])
        if line and line != "Portero":
            line_counts[line] += 1
    d, m, f = line_counts["Defensa"], line_counts["Mediocampista"], line_counts["Delantero"]
    # Match to common formation by ratio
    if d >= 5:
        return "5-3-2" if f <= 2 else "5-4-1"
    if f >= 3 and m <= 3:
        return "3-4-3" if d <= 3 else "4-3-3"
    if m >= 5:
        return "3-5-2" if d <= 3 else "4-2-3-1"
    if d == 4 and m == 4:
        return "4-4-2"
    if d == 4 and m == 3:
        return "4-3-3"
    return "4-4-2"


def get_counter_score(own: str, rival: str) -> tuple[int, bool]:
    """Return (score, is_estimated). is_estimated=True when the pair is not in COUNTER_MATRIX."""
    score = COUNTER_MATRIX.get((own, rival))
    if score is None:
        return 50, True
    return score, False


def draw_pitch_with_teams(own_form: str, rival_form: str,
                          own_players: list[dict], rival_players: list[dict],
                          own_team: str, rival_team: str) -> plt.Figure:
    """Draw football pitch with both formations overlaid."""
    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(8, 11))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_facecolor("#1a2332")
    fig.patch.set_facecolor("#0e1117")
    ax.set_aspect("equal")
    ax.axis("off")

    # Pitch outline
    pitch_rect = mpatches.FancyBboxPatch((5, 2), 90, 96, linewidth=2,
                                          edgecolor="#00a652", facecolor="#1e3a2a",
                                          boxstyle="round,pad=0")
    ax.add_patch(pitch_rect)

    # Halfway line
    ax.axhline(50, xmin=0.05, xmax=0.95, color="#00a652", linewidth=1.5, alpha=0.7)

    # Centre circle
    centre = plt.Circle((50, 50), 10, fill=False, color="#00a652", linewidth=1.5, alpha=0.7)
    ax.add_patch(centre)
    ax.plot(50, 50, "o", color="#00a652", markersize=4)

    # Goal boxes
    for y_start, height in [(2, 12), (86, 12)]:
        box = mpatches.FancyBboxPatch((25, y_start), 50, height, linewidth=1.5,
                                       edgecolor="#00a652", facecolor="none",
                                       boxstyle="round,pad=0")
        ax.add_patch(box)
        small_box = mpatches.FancyBboxPatch((37, y_start), 26, 6, linewidth=1,
                                             edgecolor="#00a652", facecolor="none",
                                             boxstyle="round,pad=0")
        ax.add_patch(small_box)

    # Plot own team (bottom half, blue)
    own_positions = FORMATION_POSITIONS.get(own_form, FORMATION_POSITIONS["4-4-2"])
    own_names = [p["nombre"].split()[0] for p in own_players[:11]]
    for i, (label, x, y) in enumerate(own_positions):
        name = own_names[i] if i < len(own_names) else label
        ax.plot(x, y, "o", color="#4a9eff", markersize=14, zorder=5)
        ax.text(x, y, name[:8], ha="center", va="center",
                fontsize=5.5, color="white", fontweight="bold", zorder=6)

    # Plot rival team (top half, red) — mirror y positions
    rival_positions = FORMATION_POSITIONS.get(rival_form, FORMATION_POSITIONS["4-4-2"])
    rival_names = [p["nombre"].split()[0] for p in rival_players[:11]]
    for i, (label, x, y) in enumerate(rival_positions):
        mirrored_y = 100 - y
        name = rival_names[i] if i < len(rival_names) else label
        ax.plot(x, mirrored_y, "o", color="#ff4a4a", markersize=14, zorder=5)
        ax.text(x, mirrored_y, name[:8], ha="center", va="center",
                fontsize=5.5, color="white", fontweight="bold", zorder=6)

    ax.text(50, 97.5, f"⬆ {rival_team} ({rival_form})", ha="center", va="top",
            color="#ff4a4a", fontsize=9, fontweight="bold")
    ax.text(50, 2.5, f"⬇ {own_team} ({own_form})", ha="center", va="bottom",
            color="#4a9eff", fontsize=9, fontweight="bold")

    return fig


# ── Page layout ───────────────────────────────────────────────────────────────

st.markdown(
    '<h1 style="color:#00a652;">🤖 IA Predictiva — Modelos Tácticos</h1>',
    unsafe_allow_html=True,
)
st.markdown("Simulación táctica con datos de la Primera División de Chile 2026.")

col_own, col_rival = st.columns(2)

with col_own:
    own_team = st.selectbox("🔵 Tu equipo", EQUIPOS_CHILE, key="pred_own")

with col_rival:
    rival_options = [t for t in EQUIPOS_CHILE if t != own_team]
    rival_team = st.selectbox("🔴 Equipo rival", rival_options, key="pred_rival")

own_players = get_team_players(own_team)
rival_players = get_team_players(rival_team)

if len(own_players) < 11:
    st.warning(
        f"⚠️ **{own_team}** tiene solo {len(own_players)} jugadores en la base de datos "
        f"(se necesitan 11 para un XI completo). Algunas posiciones pueden quedar sin cobertura exacta."
    )
if len(rival_players) < 11:
    st.warning(
        f"⚠️ **{rival_team}** tiene solo {len(rival_players)} jugadores en la base de datos "
        f"(se necesitan 11 para un XI completo). Algunas posiciones pueden quedar sin cobertura exacta."
    )

inferred_rival_form = infer_formation(rival_players)

st.markdown("---")
st.subheader("📊 Formación rival inferida")
st.info(
    f"Basado en la composición posicional del plantel de **{rival_team}**, "
    f"la formación más probable es: **{inferred_rival_form}**"
)

# Formation selector for own team
st.markdown("---")
col_form_own, col_form_rival = st.columns(2)
with col_form_own:
    own_form = st.selectbox("Formación propia", list(FORMATIONS.keys()), index=0, key="pred_own_form")
with col_form_rival:
    rival_form = st.selectbox(
        "Formación rival (ajustar si difiere)",
        list(FORMATIONS.keys()),
        index=list(FORMATIONS.keys()).index(inferred_rival_form),
        key="pred_rival_form",
    )

# Counter-attack probability
st.markdown("---")
st.subheader("⚡ Probabilidad de Contraataque")

counter_score, counter_estimated = get_counter_score(own_form, rival_form)
if counter_estimated:
    st.caption(
        f"ℹ️ La combinación **{own_form} vs {rival_form}** no está en la tabla de referencia; "
        "se muestra una estimación neutral (50%)."
    )

fig_gauge = go.Figure(go.Indicator(
    mode="gauge+number",
    value=counter_score,
    title={"text": f"Probabilidad de Contraataque<br>{own_form} vs {rival_form}", "font": {"color": "#fafafa"}},
    gauge={
        "axis": {"range": [0, 100], "tickcolor": "#fafafa"},
        "bar": {"color": "#00a652"},
        "steps": [
            {"range": [0, 40],  "color": "#1a2332"},
            {"range": [40, 70], "color": "#2a4a3a"},
            {"range": [70, 100],"color": "#1a3a2a"},
        ],
        "threshold": {
            "line": {"color": "#f0c040", "width": 4},
            "thickness": 0.75,
            "value": counter_score,
        },
    },
    number={"suffix": "%", "font": {"color": "#00a652", "size": 36}},
))
fig_gauge.update_layout(
    template="plotly_dark", paper_bgcolor="#0e1117", height=300,
    font={"color": "#fafafa"},
)
st.plotly_chart(fig_gauge, use_container_width=True)

# Tactical scoring — rank all own formations vs selected rival
st.markdown("---")
st.subheader("🏆 Ranking Táctico de Formaciones vs " + rival_team)

scores = {
    form: TACTICAL_MATRIX.get(form, {}).get(rival_form, 50)
    for form in FORMATIONS
}
sorted_forms = sorted(scores.items(), key=lambda x: x[1], reverse=True)
forms_list, scores_list = zip(*sorted_forms)

colors = ["#00a652" if s >= 65 else "#f0c040" if s >= 55 else "#ff4a4a" for s in scores_list]

fig_bar = go.Figure(go.Bar(
    x=list(forms_list), y=list(scores_list),
    marker_color=colors,
    text=[f"{s}%" for s in scores_list],
    textposition="outside",
))
fig_bar.update_layout(
    template="plotly_dark",
    paper_bgcolor="#0e1117",
    plot_bgcolor="#161a23",
    title=f"Ventaja táctica de cada formación vs {rival_form}",
    yaxis={"range": [0, 100], "title": "Puntuación táctica"},
    xaxis={"title": "Formación propia"},
    font={"color": "#fafafa"},
    height=380,
)
st.plotly_chart(fig_bar, use_container_width=True)

best_form = sorted_forms[0][0]
st.success(f"✅ Formación óptima contra **{rival_team}** ({rival_form}): **{best_form}** con puntuación **{sorted_forms[0][1]}%**")

# Field visualisation
st.markdown("---")
st.subheader("⚽ Visualización de Alineaciones en el Campo")

fig_pitch = draw_pitch_with_teams(
    own_form, rival_form, own_players, rival_players, own_team, rival_team
)
st.pyplot(fig_pitch, use_container_width=True)
plt.close(fig_pitch)
