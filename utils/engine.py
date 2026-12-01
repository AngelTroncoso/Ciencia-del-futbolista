import altair as alt
import pandas as pd

from collections import Counter

ATTRS = ["velocidad", "resistencia", "fuerza", "agilidad", "tecnica"]

POSITION_LABELS = {
    "GK": "Portero", "CB": "Central", "LB": "Lateral izq.", "RB": "Lateral der.",
    "DM": "Pivote", "CM": "Centrocampista", "AM": "Mediapunta",
    "LW": "Extremo izq.", "RW": "Extremo der.", "ST": "Delantero",
}

# Altura ideal (cm) por demarcacion, sintetizada de estudios antropometricos.
IDEAL_HEIGHT = {"GK": 192, "CB": 187, "LB": 178, "RB": 178, "DM": 183,
                "CM": 177, "AM": 178, "LW": 178, "RW": 178, "ST": 186}

# Coordenadas base (x 0-68, y 0-105) para el campo vertical.
# Las demarcaciones repetidas se reparten en horizontal segun SLOT_SPREAD.
SLOT_XY = {
    "GK": (34, 6), "LB": (12, 24), "CB": (34, 18), "RB": (56, 24),
    "DM": (34, 42), "CM": (34, 54), "AM": (34, 66),
    "LW": (13, 76), "RW": (55, 76), "ST": (34, 90),
}

SLOT_SPREAD = {"CB": 16, "DM": 12, "CM": 18, "ST": 12}

FORMATIONS = {
    "4-3-3": ["GK", "LB", "CB", "CB", "RB", "CM", "CM", "CM", "LW", "ST", "RW"],
    "4-4-2": ["GK", "LB", "CB", "CB", "RB", "LW", "CM", "CM", "RW", "ST", "ST"],
    "4-2-3-1": ["GK", "LB", "CB", "CB", "RB", "DM", "DM", "LW", "AM", "RW", "ST"],
    "3-5-2": ["GK", "CB", "CB", "CB", "LB", "RB", "CM", "CM", "CM", "ST", "ST"],
}


def height_rating(height_cm: float, slot: str) -> float:
    """Puntuacion de altura segun cercania al ideal cientifico de la demarcacion."""
    ideal = IDEAL_HEIGHT[slot]
    penalty = min(100.0, abs(height_cm - ideal) * 4.0)
    return 100.0 - penalty


def physical_score(row: dict) -> float:
    """Condicion fisica global: media de los atributos fisicos puros."""
    return round((row["velocidad"] + row["resistencia"] + row["fuerza"]) / 3, 1)


def slot_score(row: dict, slot: str, weights: dict[str, float]) -> float:
    """Puntuacion de un jugador para una demarcacion con pesos del usuario."""
    components = [
        (row["velocidad"], weights["velocidad"]),
        (row["resistencia"], weights["resistencia"]),
        (row["fuerza"], weights["fuerza"]),
        (row["agilidad"], weights["agilidad"]),
        (row["tecnica"], weights["tecnica"]),
        (height_rating(row["altura_cm"], slot), weights["altura"]),
    ]
    total_w = sum(w for _, w in components) or 1.0
    return sum(v * w for v, w in components) / total_w


def select_team(df: pd.DataFrame, formation: str, weights: dict[str, float]) -> pd.DataFrame:
    """Seleccion greedy del mejor once disponible para la formacion dada."""
    slots = FORMATIONS[formation]
    slot_totals = Counter(slots)
    seen: Counter = Counter()
    chosen_idx: set[int] = set()
    rows = []
    for slot in slots:
        candidates = df[df["compatible"].apply(lambda ps, s=slot: s in ps)]
        candidates = candidates[~candidates.index.isin(chosen_idx)]
        if candidates.empty:
            continue
        scores = candidates.apply(lambda r, s=slot: slot_score(r, s, weights), axis=1)
        best = scores.idxmax()
        chosen_idx.add(best)
        player = df.loc[best]
        x, y = SLOT_XY[slot]
        if slot_totals[slot] > 1:
            offset = seen[slot] - (slot_totals[slot] - 1) / 2
            x = min(62.0, max(6.0, x + offset * SLOT_SPREAD.get(slot, 10)))
        seen[slot] += 1
        rows.append({
            "slot": slot, "demarcacion": POSITION_LABELS[slot],
            "nombre": player["nombre"], "pais": player["pais"],
            "era": player["era"], "altura_cm": player["altura_cm"],
            "velocidad": player["velocidad"], "resistencia": player["resistencia"],
            "fuerza": player["fuerza"], "agilidad": player["agilidad"],
            "tecnica": player["tecnica"],
            "altura_ajuste": round(height_rating(player["altura_cm"], slot), 1),
            "cond_fisica": physical_score(player),
            "puntuacion": round(scores.loc[best], 1),
            "x": x, "y": y,
        })
    return pd.DataFrame(rows)


def pitch_chart(team: pd.DataFrame) -> alt.Chart:
    """Campo vertical con el once elegido."""
    pitch = alt.Chart(pd.DataFrame({"x": [0], "x2": [68], "y": [0], "y2": [105]})).mark_rect(
        fill="#1b5e20", opacity=0.9
    ).encode(x=alt.X("x:Q", scale=alt.Scale(domain=[0, 68]), title=None),
             x2="x2:Q", y=alt.Y("y:Q", scale=alt.Scale(domain=[0, 105]), title=None), y2="y2:Q")

    lines = alt.Chart(pd.DataFrame({"y": [52.5]})).mark_rule(color="white", opacity=0.6).encode(y="y:Q")

    boxes = alt.Chart(pd.DataFrame({
        "x": [13.8, 13.8, 0, 0], "x2": [54.2, 54.2, 68, 68],
        "y": [0, 88.5, 88.5, 0], "y2": [16.5, 105, 105, 16.5],
    })).mark_rect(fill=None, stroke="white", opacity=0.6).encode(x="x:Q", x2="x2:Q", y="y:Q", y2="y2:Q")

    spots = alt.Chart(team).mark_circle(size=700, color="#ffffff", opacity=0.9).encode(
        x=alt.X("x:Q", scale=alt.Scale(domain=[0, 68])),
        y=alt.Y("y:Q", scale=alt.Scale(domain=[0, 105])),
        tooltip=["nombre", "demarcacion", "puntuacion"],
    )

    labels = alt.Chart(team).mark_text(color="#1b5e20", fontSize=11, fontWeight="bold", dy=22).encode(
        x="x:Q", y="y:Q", text="nombre",
    )

    roles = alt.Chart(team).mark_text(color="#a5d6a7", fontSize=10, dy=-18).encode(
        x="x:Q", y="y:Q", text=alt.Text("slot"),
    )

    return (pitch + boxes + lines + spots + labels + roles).properties(
        height=560, title="Once ideal"
    ).configure_view(stroke=None)


IDEAL_PROFILE = {
    "GK": {"velocidad": 55, "resistencia": 60, "fuerza": 75, "agilidad": 88, "tecnica": 75},
    "CB": {"velocidad": 70, "resistencia": 78, "fuerza": 82, "agilidad": 78, "tecnica": 80},
    "LB": {"velocidad": 82, "resistencia": 86, "fuerza": 70, "agilidad": 82, "tecnica": 80},
    "RB": {"velocidad": 82, "resistencia": 86, "fuerza": 70, "agilidad": 82, "tecnica": 80},
    "DM": {"velocidad": 72, "resistencia": 88, "fuerza": 78, "agilidad": 76, "tecnica": 82},
    "CM": {"velocidad": 72, "resistencia": 88, "fuerza": 72, "agilidad": 82, "tecnica": 90},
    "AM": {"velocidad": 72, "resistencia": 80, "fuerza": 68, "agilidad": 88, "tecnica": 94},
    "LW": {"velocidad": 88, "resistencia": 78, "fuerza": 68, "agilidad": 86, "tecnica": 88},
    "RW": {"velocidad": 88, "resistencia": 78, "fuerza": 68, "agilidad": 86, "tecnica": 88},
    "ST": {"velocidad": 86, "resistencia": 78, "fuerza": 80, "agilidad": 84, "tecnica": 90},
}


def attribute_bars(player: pd.Series) -> alt.Chart:
    """Barras horizontales con los atributos de un jugador."""
    data = pd.DataFrame({
        "atributo": ["Velocidad", "Resistencia", "Fuerza", "Agilidad", "Tecnica"],
        "valor": [player["velocidad"], player["resistencia"], player["fuerza"],
                  player["agilidad"], player["tecnica"]],
    })
    return alt.Chart(data).mark_bar(cornerRadius=3).encode(
        x=alt.X("valor:Q", scale=alt.Scale(domain=[0, 100]), title=None),
        y=alt.Y("atributo:N", sort="-y", title=None),
        color=alt.value("#2e7d32"),
        tooltip=["atributo", "valor"],
    ).properties(height=220)
