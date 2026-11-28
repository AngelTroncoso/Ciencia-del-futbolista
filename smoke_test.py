import sys

sys.path.insert(0, r"C:\Users\angel\OneDrive\Escritorio\capacidad")

from streamlit.testing.v1 import AppTest

PROJECT = r"C:\Users\angel\OneDrive\Escritorio\capacidad"
failures = []

for name, path in [
    ("app", PROJECT + r"\app.py"),
    ("equipo_perfecto", PROJECT + r"\app_pages\equipo_perfecto.py"),
    ("ciencia", PROJECT + r"\app_pages\ciencia.py"),
    ("jugadores", PROJECT + r"\app_pages\jugadores.py"),
    ("duelo", PROJECT + r"\app_pages\duelo.py"),
    ("datos_reales", PROJECT + r"\app_pages\datos_reales.py"),
]:
    at = AppTest.from_file(path, default_timeout=240 if name == "datos_reales" else 60)
    at.run()
    exc = at.exception
    if exc:
        failures.append((name, str(exc[0].value)))
        print(f"FAIL {name}: {exc[0].value}")
    else:
        print(f"OK   {name}")

# Smoke test del motor: todas las formaciones devuelven 11 jugadores sin filtros.
sys.path.insert(0, PROJECT)
import pandas as pd
from utils.engine import FORMATIONS, select_team
from utils.players import PLAYERS

df = pd.DataFrame(PLAYERS)
weights = {"velocidad": 10, "resistencia": 10, "fuerza": 10, "agilidad": 8, "altura": 8, "tecnica": 14}
for form, slots in FORMATIONS.items():
    team = select_team(df, form, weights)
    print(f"{'OK  ' if len(team) == len(slots) else 'FAIL'} seleccion {form}: {len(team)} jugadores")
    if len(team) != len(slots):
        failures.append((form, f"{len(team)} de {len(slots)}"))
    dupes = team["nombre"].duplicated().sum()
    if dupes:
        failures.append((form, f"{dupes} jugadores repetidos"))
        print(f"FAIL seleccion {form}: jugadores repetidos")
    coord_dupes = team[["x", "y"]].duplicated().sum()
    if coord_dupes:
        failures.append((form, f"{coord_dupes} coordenadas solapadas"))
        print(f"FAIL seleccion {form}: {coord_dupes} coordenadas solapadas")
    else:
        print(f"OK   coordenadas unicas {form}: " + ", ".join(
            f"{r['nombre']}({r['x']:.0f},{r['y']:.0f})" for _, r in team.iterrows()
        ))

print("\nRESULTADO:", "TODO OK" if not failures else f"{len(failures)} fallos")
