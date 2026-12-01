import streamlit as st
from mplsoccer import Radar

from utils.data import load_players
from utils.styles import inject_css

inject_css()

st.title("Duelo de leyendas")
st.markdown(
    "Compara el perfil físico y técnico estimado de dos o tres jugadores en un radar "
    "profesional generado con mplsoccer, la misma herramienta que usan analistas "
    "de clubes europeos."
)

df = load_players().sort_values("nombre").reset_index(drop=True)
names = df["nombre"].tolist()

# ── Player selectors ──────────────────────────────────────────────────────────
col_a, col_b, col_c = st.columns(3)
idx_a = names.index("Diego Maradona") if "Diego Maradona" in names else 0
idx_b = names.index("Lionel Messi") if "Lionel Messi" in names else len(names) - 1
name_a = col_a.selectbox("Jugador A", names, index=idx_a, key="duel_a")
name_b = col_b.selectbox("Jugador B", names, index=idx_b, key="duel_b")

NONE_OPTION = "(Ninguno)"
third_options = [NONE_OPTION] + names
name_c_raw = col_c.selectbox("Tercer jugador (opcional)", third_options, index=0, key="duel_c")
name_c = None if name_c_raw == NONE_OPTION else name_c_raw

# ── Validation ────────────────────────────────────────────────────────────────
active = [n for n in [name_a, name_b, name_c] if n is not None]
if len(active) != len(set(active)):
    st.info("Elige jugadores distintos para el duelo.")
    st.stop()

# ── Data ──────────────────────────────────────────────────────────────────────
row_a = df[df["nombre"] == name_a].iloc[0]
row_b = df[df["nombre"] == name_b].iloc[0]

params = ["Velocidad", "Resistencia", "Fuerza", "Agilidad", "Tecnica"]
values_a = [row_a["velocidad"], row_a["resistencia"], row_a["fuerza"], row_a["agilidad"], row_a["tecnica"]]
values_b = [row_b["velocidad"], row_b["resistencia"], row_b["fuerza"], row_b["agilidad"], row_b["tecnica"]]

if name_c:
    row_c = df[df["nombre"] == name_c].iloc[0]
    values_c = [row_c["velocidad"], row_c["resistencia"], row_c["fuerza"], row_c["agilidad"], row_c["tecnica"]]
else:
    row_c = None
    values_c = None

# ── Radar chart ───────────────────────────────────────────────────────────────
radar = Radar(params, [0] * len(params), [100] * len(params),
              num_rings=5, ring_width=1, center_circle_radius=1)

fig, ax = radar.setup_axis(facecolor="#161a23", figsize=(9, 9))
fig.patch.set_facecolor("#0e1117")
radar.draw_circles(ax=ax, facecolor="#161a23", edgecolor="#3c4457")

if name_c:
    # Three-way: draw A vs B first, then overlay C
    radar.draw_radar_compare(
        values_a, values_b, ax=ax,
        kwargs_radar={"facecolor": "#00a652", "alpha": 0.45, "edgecolor": "#00ff88"},
        kwargs_compare={"facecolor": "#e63946", "alpha": 0.45, "edgecolor": "#ff6b6b"},
    )
    # Overlay third player using draw_radar
    radar.draw_radar(
        values_c, ax=ax,
        kwargs_radar={"facecolor": "#f0c040", "alpha": 0.40, "edgecolor": "#ffd700"},
    )
else:
    radar.draw_radar_compare(
        values_a, values_b, ax=ax,
        kwargs_radar={"facecolor": "#00a652", "alpha": 0.55, "edgecolor": "#00ff88"},
        kwargs_compare={"facecolor": "#e63946", "alpha": 0.55, "edgecolor": "#ff6b6b"},
    )

radar.draw_param_labels(ax=ax, color="#fafafa", fontsize=13)
radar.draw_range_labels(ax=ax, color="#8b93a7", fontsize=9)

# Legend lines below chart
legend_y = -0.06
ax.text(0.5, legend_y, name_a, transform=ax.transAxes, ha="center", color="#00ff88", fontsize=14, fontweight="bold")
ax.text(0.5, legend_y - 0.05, name_b, transform=ax.transAxes, ha="center", color="#ff6b6b", fontsize=14, fontweight="bold")
if name_c:
    ax.text(0.5, legend_y - 0.10, name_c, transform=ax.transAxes, ha="center", color="#ffd700", fontsize=14, fontweight="bold")

st.pyplot(fig)

# ── Attribute table ───────────────────────────────────────────────────────────
st.subheader("Atributo por atributo")

battle = []
for param, va, vb in zip(params, values_a, values_b):
    all_vals = {name_a: va, name_b: vb}
    if name_c and values_c:
        all_vals[name_c] = values_c[params.index(param)]
    winner = max(all_vals, key=all_vals.get)
    if list(all_vals.values()).count(max(all_vals.values())) > 1:
        winner = "Empate"
    row_dict = {"Atributo": param, name_a: va, name_b: vb, "Ventaja": winner}
    if name_c and values_c:
        row_dict[name_c] = values_c[params.index(param)]
    battle.append(row_dict)

col_config = {
    name_a: st.column_config.ProgressColumn(name_a, min_value=0, max_value=100),
    name_b: st.column_config.ProgressColumn(name_b, min_value=0, max_value=100),
}
if name_c:
    col_config[name_c] = st.column_config.ProgressColumn(name_c, min_value=0, max_value=100)

st.dataframe(battle, hide_index=True, column_config=col_config)

# ── Score summary ─────────────────────────────────────────────────────────────
players_in_duel = [name_a, name_b] + ([name_c] if name_c else [])
wins = {p: sum(1 for b in battle if b["Ventaja"] == p) for p in players_in_duel}

max_wins = max(wins.values())
leaders = [p for p, w in wins.items() if w == max_wins]

if len(leaders) > 1:
    st.markdown(f"Empate entre **{' y '.join(leaders)}** con **{max_wins}** victorias cada uno.")
else:
    winner = leaders[0]
    scores_str = " | ".join(f"{p}: {wins[p]}" for p in players_in_duel)
    st.markdown(
        f":green[Gana **{winner}** — Resultado: {scores_str} (de {len(params)} atributos)]"
    )
