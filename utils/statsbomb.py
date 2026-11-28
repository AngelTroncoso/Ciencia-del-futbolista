import json
import urllib.request

import pandas as pd

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"

# Mundial Qatar 2022 (competencia 43, temporada 3) en los datos abiertos.
DEFAULT_COMPETITION = (43, 3)


def fetch_json(url: str, timeout: int = 30):
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.loads(response.read().decode())


def matches_url(competition_id: int, season_id: int) -> str:
    return f"{BASE}/matches/{competition_id}/{season_id}.json"


def matches_table(matches: list[dict]) -> pd.DataFrame:
    rows = []
    for m in matches:
        rows.append({
            "match_id": m["match_id"],
            "partido": f"{m['home_team']['home_team_name']} vs {m['away_team']['away_team_name']}",
            "fecha": m["match_date"][:10],
            "marcador": f"{m['home_score']} - {m['away_score']}",
        })
    return pd.DataFrame(rows).sort_values("fecha", ascending=False)


def player_passes(events: list[dict]) -> pd.DataFrame:
    """Pases por jugador del partido, para elegir a quien analizar."""
    df = pd.json_normalize(events)
    passes = df[df["type.name"] == "Pass"]
    counts = passes.groupby("player.name").size().sort_values(ascending=False)
    return counts.reset_index().rename(columns={"player.name": "jugador", 0: "pases"})


def event_locations(events: list[dict], event_type: str, player: str) -> pd.DataFrame:
    """Ubicaciones de inicio de los eventos de un tipo para un jugador."""
    df = pd.json_normalize(events)
    mask = (df["type.name"] == event_type) & (df["player.name"] == player)
    sub = df[mask].copy()
    if sub.empty or "location" not in sub.columns:
        return pd.DataFrame(columns=["x", "y", "xg", "es_gol"])
    locs = sub["location"].dropna()
    out = pd.DataFrame({"x": [l[0] for l in locs], "y": [l[1] for l in locs]})
    if event_type == "Shot":
        out["xg"] = pd.to_numeric(sub["shot.statsbomb_xg"], errors="coerce").fillna(0).values
        out["es_gol"] = (sub["shot.outcome.name"] == "Goal").values
    return out
