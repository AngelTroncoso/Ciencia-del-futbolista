import streamlit as st
from mplsoccer import Radar

from utils.data import load_players

st.title("Duelo de leyendas")
st.markdown(
    "Compara el perfil fisico y tecnico estimado de dos jugadores en un radar "
    "profesional generado con mplsoccer, la misma herramienta que usan analistas "
    "de clubes europeos."
)

df = load_players().sort_values("nombre").reset_index(drop=True)
names = df["nombre"].tolist()

col_a, col_b = st.columns(2)
idx_a = names.index("Diego Maradona") if "Diego Maradona" in names else 0
idx_b = names.index("Lionel Messi") if "Lionel Messi" in names else len(names) - 1
name_a = col_a.selectbox("Jugador A", names, index=idx_a, key="duel_a")
name_b = col_b.selectbox("Jugador B", names, index=idx_b, key="duel_b")

if name_a == name_b:
    st.info("Elegi dos jugadores distintos para el duelo.")
    st.stop()

row_a = df[df["nombre"] == name_a].iloc[0]
row_b = df[df["nombre"] == name_b].iloc[0]

params = ["Velocidad", "Resistencia", "Fuerza", "Agilidad", "Tecnica"]
values_a = [row_a["velocidad"], row_a["resistencia"], row_a["fuerza"], row_a["agilidad"], row_a["tecnica"]]
values_b = [row_b["velocidad"], row_b["resistencia"], row_b["fuerza"], row_b["agilidad"], row_b["tecnica"]]

radar = Radar(params, [0] * len(params), [100] * len(params),
              num_rings=5, ring_width=1, center_circle_radius=1)

fig, ax = radar.setup_axis(facecolor="#161a23", figsize=(9, 9))
fig.patch.set_facecolor("#0e1117")
radar.draw_circles(ax=ax, facecolor="#161a23", edgecolor="#3c4457")
radar.draw_radar_compare(
    values_a, values_b, ax=ax,
    kwargs_radar={"facecolor": "#00a652", "alpha": 0.55, "edgecolor": "#00ff88"},
    kwargs_compare={"facecolor": "#e63946", "alpha": 0.55, "edgecolor": "#ff6b6b"},
)
radar.draw_param_labels(ax=ax, color="#fafafa", fontsize=13)
radar.draw_range_labels(ax=ax, color="#8b93a7", fontsize=9)
ax.text(0.5, -0.06, name_a, transform=ax.transAxes, ha="center", color="#00ff88", fontsize=14, fontweight="bold")
ax.text(0.5, -0.11, name_b, transform=ax.transAxes, ha="center", color="#ff6b6b", fontsize=14, fontweight="bold")
st.pyplot(fig)

st.subheader("Atributo por atributo")
battle = []
for param, va, vb in zip(params, values_a, values_b):
    winner = name_a if va > vb else name_b if vb > va else "Empate"
    battle.append({"Atributo": param, name_a: va, name_b: vb, "Ventaja": winner})
st.dataframe(battle, hide_index=True, column_config={
    name_a: st.column_config.ProgressColumn(name_a, min_value=0, max_value=100),
    name_b: st.column_config.ProgressColumn(name_b, min_value=0, max_value=100),
})

wins_a = sum(1 for b in battle if b["Ventaja"] == name_a)
wins_b = sum(1 for b in battle if b["Ventaja"] == name_b)
if wins_a == wins_b:
    st.markdown(f"Empate total: **{wins_a} - {wins_b}**")
else:
    winner, score = (name_a, wins_a) if wins_a > wins_b else (name_b, wins_b)
    st.markdown(
        f":green[Gana **{winner}** en {score} de 5 atributos físicos y técnicos estimados.]"
    )
