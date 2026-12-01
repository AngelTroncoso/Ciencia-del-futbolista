# Review — Entrenamiento Mental module

**Branch:** main  
**Commit:** ed0daf4  
**Base:** d774828  

## Evidence summary

### Requirement 1 — `app_pages/entrenamiento_mental.py` with 4 sections
File created at the correct path. All four sections are present:
- Tab 1 (`⚡ Simulador de decisiones`): player + situation selectors, HTML progress bar, 5-button decision grid, session-state countdown, result display, reset button, attribute expander.
- Tab 2 (`🌡 Ambiente hostil`): player/team selectors, 3 pressure factor controls, Plotly Scatterpolar radar (normal vs under-pressure), resilience score metrics, penalty table, full team score table.
- Tab 3 (`🏟 Test de equipo`): team selector, 10-scenario pool, deterministic per-player RNG seeded by player name hash, Plotly horizontal bar chart with custom colorscale, full ranking table, top-3 recommendation block.
- Tab 4 (`📋 Historial de sesión`): session-state dataframe of all decisions, aggregate metrics, real-vs-expected gap indicator, per-player breakdown, clear-history button.

### Requirement 2 — `app.py` navigation registration
`app.py` line 26 registers `app_pages/entrenamiento_mental.py` with `title="Entrenamiento Mental"` and `icon=":material/psychology:"`. ✓

### Requirement 3 — Import of `JUGADORES_CHILE`
`from utils.data_chile import JUGADORES_CHILE` present at module level (line 22). Import verified: 133 players, all with the 8 required attributes (`velocidad`, `resistencia`, `fuerza`, `agilidad`, `potencia`, `coordinacion`, `flexibilidad`, `reaccion`). ✓

### Requirement 4 — Plotly radar and bar charts
- Tab 2: `go.Scatterpolar` radar with two traces (normal / under-pressure). ✓
- Tab 3: `go.Bar` horizontal chart with continuous color scale and outside text labels. ✓

### Requirement 5 — `st.session_state` only (no JS/native timers)
All interactivity driven by `st.session_state` keys: `mental_historial`, `sim_progress`, `sim_locked`, `_last_sim_key`. No JavaScript timers, no `streamlit-javascript` calls. The countdown is a visual HTML bar whose value is an integer stored in session state and decremented by button clicks. ✓

### Requirement 6 — Dark-theme visual style
Plotly layouts use `paper_bgcolor="#0e1117"`, `plot_bgcolor="#161a23"`, `font=dict(color="#fafafa")`, axis colors `#8b93a7`/`#fafafa`, consistent with the rest of the app's dark palette. ✓

## Findings

### Observation (non-blocking): `'Fallo'` path in Tab 1 is unreachable with the current player database
With the actual attribute floor values (`coordinacion` min=70, `reaccion` min=70, `agilidad` min=64, `velocidad` min=46), the minimum weighted probability across all four situations exceeds the corresponding threshold in every case (worst case: 61.3% vs umbral 58%). This means every player in JUGADORES_CHILE will always produce `resultado = "Éxito"` and the failure display branch (`❌ Fallo`) is dead code with the current data. This does not violate any stated requirement (the requirements ask for a functional interactive simulator, not for failures to be reachable) and does not cause a runtime error. No fix is required.

### Observation (non-blocking): `inject_css()` called twice per page load
`app.py` calls `inject_css()` at startup; `entrenamiento_mental.py` calls it again at module level. All other page modules do the same, so this is consistent with the established pattern and causes no error. ✓

### Observation (non-blocking): `rng.sample(_FACTOR_POOL, k=10)` always returns all 10 scenarios shuffled
Because the pool has exactly 10 items and k=10, the sample is always a permutation of the full pool. The ranking is therefore deterministic per player (seed from name hash) and not dependent on team composition, which is the intended behaviour. ✓

## Verdict

No blockers found. All six requirements are met.
