"""IA Balón Parado — Análisis de set-pieces para Chile Primera División 2026."""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import streamlit as st

from utils.data_chile import JUGADORES_CHILE, EQUIPOS_CHILE
from utils.styles import inject_css

inject_css()

# ── Zone definitions (x, y, label) for the box ───────────────────────────────
# Half-pitch: (0,0) = bottom-left, (68,52.5) = top of penalty area
BOX_ZONES = [
    (20, 38, "Poste lejano"),
    (34, 46, "Centro alto"),
    (48, 38, "Poste cercano"),
    (20, 28, "Lateral lejano"),
    (34, 32, "Punto penal"),
    (48, 28, "Lateral cercano"),
]

CORNER_POS = (2, 50)   # corner kick position (left corner)
FREE_KICK_POS = (25, 42)  # free kick position

# xG weights per zone (higher = more dangerous)
ZONE_XG = {
    "Poste lejano": 0.12,
    "Centro alto": 0.18,
    "Poste cercano": 0.15,
    "Lateral lejano": 0.08,
    "Punto penal": 0.22,
    "Lateral cercano": 0.10,
}


def get_team_players(team: str) -> list[dict]:
    return [p for p in JUGADORES_CHILE if p["equipo"] == team]


def assign_zones(players: list[dict]) -> dict[str, dict]:
    """Assign players to box zones based on physical attributes."""
    outfield = [p for p in players if p["posicion"] != "Portero"]
    zone_assignments = {}

    # Rank players by role suitability per zone
    scored = []
    for p in outfield:
        near_post_score = p["fuerza"] + p["reaccion"]
        penalty_spot_score = p["fuerza"] + p["reaccion"] + p["potencia"]
        far_post_score = p["velocidad"] + p["agilidad"]
        wide_score = p["velocidad"] + p["agilidad"] + p["reaccion"]
        scored.append((p, near_post_score, penalty_spot_score, far_post_score, wide_score))

    used = set()

    # Penalty spot — highest penalty_spot_score
    best = sorted(scored, key=lambda x: x[2], reverse=True)
    for p, *_ in best:
        if p["nombre"] not in used:
            zone_assignments["Punto penal"] = p
            used.add(p["nombre"])
            break

    # Near post — highest near_post_score
    best = sorted(scored, key=lambda x: x[1], reverse=True)
    for p, *_ in best:
        if p["nombre"] not in used:
            zone_assignments["Poste cercano"] = p
            used.add(p["nombre"])
            break

    # Far post — highest far_post_score
    best = sorted(scored, key=lambda x: x[3], reverse=True)
    for p, *_ in best:
        if p["nombre"] not in used:
            zone_assignments["Poste lejano"] = p
            used.add(p["nombre"])
            break

    # Centre high — next highest penalty_spot
    best = sorted(scored, key=lambda x: x[2], reverse=True)
    for p, *_ in best:
        if p["nombre"] not in used:
            zone_assignments["Centro alto"] = p
            used.add(p["nombre"])
            break

    # Wide runs — highest wide_score
    for zone in ["Lateral cercano", "Lateral lejano"]:
        best = sorted(scored, key=lambda x: x[4], reverse=True)
        for p, *_ in best:
            if p["nombre"] not in used:
                zone_assignments[zone] = p
                used.add(p["nombre"])
                break

    return zone_assignments


def get_best_zone(piece_type: str, kick_pos: tuple) -> str:
    """Return the most dangerous zone given piece type and kick position.

    For a corner (kick from the flank, x near 0 or 68) or a wide free kick
    (kick_pos x < 20 or x > 48), the near-post or far-post zones are dominant.
    For central free kicks the penalty-spot and centre zones lead.
    """
    if piece_type == "Penalti":
        return "Punto penal"

    kx = kick_pos[0]
    # Wide delivery — corner from the left flag or wide free kick
    if kx <= 20:
        return "Poste lejano"      # delivery from left → far-post run dominant
    if kx >= 48:
        return "Poste cercano"     # delivery from right → near-post dominant
    # Central or semi-central free kick
    if piece_type == "Falta":
        return "Centro alto"
    return "Punto penal"


def find_best_penalty_taker(players: list[dict]) -> dict:
    outfield = [p for p in players if p["posicion"] != "Portero"]
    return max(outfield, key=lambda p: p["velocidad"] + p["coordinacion"] + p["reaccion"])


def draw_half_pitch(zone_assignments: dict, kick_pos: tuple,
                    piece_type: str, team: str, best_zone: str) -> plt.Figure:
    """Draw a half-pitch with zones and player assignments."""
    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.set_xlim(0, 68)
    ax.set_ylim(0, 52.5)
    ax.set_facecolor("#1e3a2a")
    fig.patch.set_facecolor("#0e1117")
    ax.set_aspect("equal")
    ax.axis("off")

    # Pitch outline
    ax.add_patch(mpatches.Rectangle((0, 0), 68, 52.5, linewidth=2,
                                     edgecolor="#00a652", facecolor="none"))
    # Penalty area
    ax.add_patch(mpatches.Rectangle((13.84, 0), 40.32, 16.5, linewidth=1.5,
                                     edgecolor="#00a652", facecolor="none"))
    # Goal area (6-yard box)
    ax.add_patch(mpatches.Rectangle((24.84, 0), 18.32, 5.5, linewidth=1,
                                     edgecolor="#00a652", facecolor="none"))
    # Goal posts
    ax.add_patch(mpatches.Rectangle((29.68, 0), 8.64, 1.5, linewidth=2,
                                     edgecolor="#ffffff", facecolor="#ffffff", alpha=0.8))
    # Penalty spot
    ax.plot(34, 11, "o", color="#00a652", markersize=5, zorder=5)
    # Penalty arc
    arc_angles = np.linspace(np.pi * 0.1, np.pi * 0.9, 50)
    arc_x = 34 + 9.15 * np.cos(arc_angles)
    arc_y = 11 + 9.15 * np.sin(arc_angles)
    ax.plot(arc_x, arc_y, color="#00a652", linewidth=1.2, alpha=0.7)

    # Zone boxes
    zone_colors = {
        "Punto penal": "#c41e3a",
        "Poste cercano": "#ff6b35",
        "Centro alto": "#ff4500",
        "Poste lejano": "#ff8c42",
        "Lateral cercano": "#f0c040",
        "Lateral lejano": "#f0c040",
    }

    for zone_name, (zx, zy, _) in zip(ZONE_XG.keys(), BOX_ZONES):
        color = zone_colors.get(zone_name, "#cccccc")
        alpha = 0.5 if zone_name == best_zone else 0.25
        glow = 3 if zone_name == best_zone else 1
        rect = mpatches.FancyBboxPatch((zx - 6, zy - 4), 12, 8,
                                        linewidth=glow, edgecolor=color,
                                        facecolor=color, alpha=alpha,
                                        boxstyle="round,pad=0.3")
        ax.add_patch(rect)
        player = zone_assignments.get(zone_name)
        name_label = player["nombre"].split()[0] if player else "—"
        ax.text(zx, zy + 1, name_label, ha="center", va="center",
                fontsize=7.5, color="white", fontweight="bold", zorder=6)
        ax.text(zx, zy - 2, zone_name, ha="center", va="center",
                fontsize=5.5, color="#cccccc", zorder=6)
        if zone_name == best_zone:
            ax.text(zx, zy + 3.5, "⚠ Mayor peligro", ha="center",
                    fontsize=5.5, color="#ff4500", fontweight="bold", zorder=7)

    # Kick position marker
    ax.plot(kick_pos[0], kick_pos[1], marker="*", color="#f0c040", markersize=18,
            linestyle="None", zorder=8)
    ax.text(kick_pos[0], kick_pos[1] + 2.5, f"{piece_type}\n{team}",
            ha="center", va="bottom", fontsize=7, color="#f0c040", fontweight="bold")

    # Trajectory arcs
    traj_colors = ["#00cfff", "#ff6b35", "#a8ff78"]
    traj_labels = ["Rincón interior", "Rincón exterior", "Directo rasante"]
    target_points = [(34, 16), (40, 20), (28, 12)]

    for i, (target, color, label) in enumerate(zip(target_points, traj_colors, traj_labels)):
        ctrl_x = (kick_pos[0] + target[0]) / 2 + (i - 1) * 6
        ctrl_y = (kick_pos[1] + target[1]) / 2 + 15 - i * 4
        t_vals = np.linspace(0, 1, 60)
        bx = (1 - t_vals)**2 * kick_pos[0] + 2 * (1 - t_vals) * t_vals * ctrl_x + t_vals**2 * target[0]
        by = (1 - t_vals)**2 * kick_pos[1] + 2 * (1 - t_vals) * t_vals * ctrl_y + t_vals**2 * target[1]
        ax.plot(bx, by, color=color, linewidth=2, linestyle="--", alpha=0.85, zorder=4, label=label)

    ax.legend(loc="upper right", fontsize=7, facecolor="#161a23", edgecolor="#2a2f3e",
              labelcolor="white", framealpha=0.9)
    ax.set_title(f"{piece_type} — {team}", color="#fafafa", fontsize=10, pad=8)
    return fig


def draw_penalty_goal(best_taker: dict) -> plt.Figure:
    """Draw goal-mouth probability diagram for penalty."""
    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_xlim(0, 7.32)
    ax.set_ylim(0, 2.44)
    ax.set_facecolor("#1a1a2e")
    fig.patch.set_facecolor("#0e1117")
    ax.axis("off")

    # Goal frame
    ax.add_patch(mpatches.Rectangle((0, 0), 7.32, 2.44, linewidth=3,
                                     edgecolor="#ffffff", facecolor="none"))

    # Probability zones (corners high, centre low)
    zones = [
        (0,    0,    1.8,  1.2,  0.26, "Alto izq."),
        (5.52, 0,    1.8,  1.2,  0.26, "Alto der."),
        (0,    1.2,  1.8,  1.24, 0.22, "Bajo izq."),
        (5.52, 1.2,  1.8,  1.24, 0.22, "Bajo der."),
        (1.8,  0,    3.72, 1.2,  0.12, "Centro bajo"),
        (1.8,  1.2,  3.72, 1.24, 0.08, "Centro alto"),
    ]

    max_prob = max(z[4] for z in zones)
    for x, y, w, h, prob, label in zones:
        norm = prob / max_prob
        color = f"#{int(255 * norm):02x}{int(80 * (1 - norm)):02x}20"
        ax.add_patch(mpatches.Rectangle((x, y), w, h, linewidth=1,
                                         edgecolor="#ffffff", facecolor=color, alpha=0.8))
        ax.text(x + w / 2, y + h / 2, f"{label}\n{prob:.0%}", ha="center", va="center",
                fontsize=8, color="white", fontweight="bold")

    score = best_taker["velocidad"] + best_taker["coordinacion"] + best_taker["reaccion"]
    ax.set_title(
        f"Mejor lanzador de penalti: {best_taker['nombre']} "
        f"({best_taker['equipo']}) — Score: {score}",
        color="#f0c040", fontsize=10, pad=10,
    )
    ax.text(3.66, -0.18, "⚽ Tirador", ha="center", fontsize=9, color="#00a652")

    return fig


# ── Page ──────────────────────────────────────────────────────────────────────

st.markdown(
    '<h1 style="color:#00a652;">🎯 Análisis de Balón Parado</h1>',
    unsafe_allow_html=True,
)
st.markdown("Estrategias de set-pieces para Chile Primera División 2026.")

col_team, col_piece = st.columns(2)
with col_team:
    team = st.selectbox("Seleccionar equipo", EQUIPOS_CHILE, key="bp_team")
with col_piece:
    piece_type = st.selectbox("Tipo de jugada", ["Córner", "Falta", "Penalti"], key="bp_piece")

players = get_team_players(team)

if len(players) < 11:
    st.warning(
        f"⚠️ **{team}** tiene solo {len(players)} jugadores en la base de datos. "
        "Las asignaciones de zona se harán con los jugadores disponibles."
    )

if piece_type == "Penalti":
    st.markdown("---")
    st.subheader("🥅 Diagrama de Portería — Zonas de Probabilidad")
    best_taker = find_best_penalty_taker(players)
    fig_goal = draw_penalty_goal(best_taker)
    st.pyplot(fig_goal, use_container_width=True)
    plt.close(fig_goal)

    st.success(
        f"🏆 **Mejor lanzador de penalti:** {best_taker['nombre']} "
        f"({best_taker['posicion']}, {best_taker['equipo']}) — "
        f"Velocidad {best_taker['velocidad']} · Coordinación {best_taker['coordinacion']} · "
        f"Reacción {best_taker['reaccion']}"
    )

else:
    st.markdown("---")
    kick_pos = CORNER_POS if piece_type == "Córner" else FREE_KICK_POS
    zone_assignments = assign_zones(players)
    best_zone = get_best_zone(piece_type, kick_pos)

    st.subheader(f"⚽ Diagrama de {piece_type} — {team}")
    fig_pitch = draw_half_pitch(zone_assignments, kick_pos, piece_type, team, best_zone)
    st.pyplot(fig_pitch, use_container_width=True)
    plt.close(fig_pitch)

    st.warning(
        f"⚠️ **Zona de mayor peligro:** {best_zone} "
        f"(xG estimado: {ZONE_XG[best_zone]:.0%}). "
        f"Jugador asignado: **{zone_assignments.get(best_zone, {}).get('nombre', '—')}**"
    )

    st.markdown("---")
    st.subheader("📋 Asignaciones por zona")
    for zone_name, (zx, zy, _) in zip(ZONE_XG.keys(), BOX_ZONES):
        player = zone_assignments.get(zone_name)
        if player:
            xg = ZONE_XG.get(zone_name, 0)
            st.markdown(
                f"**{zone_name}** (xG {xg:.0%}): {player['nombre']} — "
                f"Fuerza {player['fuerza']} · Velocidad {player['velocidad']} · "
                f"Reacción {player['reaccion']}"
            )
