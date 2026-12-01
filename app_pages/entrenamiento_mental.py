"""
Módulo 5 — Entrenamiento Mental
Inspirado en el concepto Coach Whisperer: simulación de ambientes hostiles
para entrenar resiliencia bajo presión.

Referencias científicas:
  - Beilock (2010): Choke — choking under pressure, degradación cognitiva bajo estrés.
  - Baumeister (1984): Choking under pressure — rendimiento bajo expectativa alta.
  - Bangsbo et al. (2006): Metabolic demands and energy provision in top-level football.
  - Mohr et al. (2003): Match performance of high-standard soccer players with special
    reference to development of fatigue.
  - Reilly et al. (2000): Anthropometric and physiological predispositions for elite soccer.
"""

import datetime
import random

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.data_chile import JUGADORES_CHILE
from utils.styles import inject_css

inject_css()

# ── Page title ────────────────────────────────────────────────────────────────

st.title("🧠 Entrenamiento Mental")
st.markdown(
    "Simulador de resiliencia y toma de decisiones bajo presión · "
    "Inspirado en el concepto **Coach Whisperer** (IA para ambientes hostiles)"
)

# ── Session-state initialisation ─────────────────────────────────────────────

if "mental_historial" not in st.session_state:
    st.session_state["mental_historial"] = []

if "sim_progress" not in st.session_state:
    st.session_state["sim_progress"] = 100  # starts full

if "sim_locked" not in st.session_state:
    st.session_state["sim_locked"] = False   # True after decision taken

# ── Attribute keys used throughout ────────────────────────────────────────────

ATRIBS = ["velocidad", "resistencia", "fuerza", "agilidad",
          "potencia", "coordinacion", "flexibilidad", "reaccion"]

# ── Helper data ───────────────────────────────────────────────────────────────

# Situaciones y sus opciones tácticas
SITUACIONES = {
    "Penalti": {
        "opciones": [
            "Centro al palo derecho",
            "Centro al palo izquierdo",
            "Raso esquina derecha",
            "Raso esquina izquierda",
            "Picar al centro alto",
        ],
        # pesos de atributos para éxito: (atrib, peso)
        "pesos": {"coordinacion": 0.35, "reaccion": 0.25, "agilidad": 0.20, "velocidad": 0.20},
        "umbral_base": 62,  # umbral mínimo de prob_exito para éxito
    },
    "Tiro libre": {
        "opciones": [
            "Por encima de la barrera centro",
            "Curva derecha a palo izquierdo",
            "Curva izquierda a palo derecho",
            "Raso por debajo de la barrera",
            "Pase corto lateral",
        ],
        "pesos": {"coordinacion": 0.40, "agilidad": 0.25, "reaccion": 0.20, "velocidad": 0.15},
        "umbral_base": 60,
    },
    "1v1 con portero": {
        "opciones": [
            "Definir al primer palo",
            "Definir al segundo palo",
            "Globito por encima del portero",
            "Recorte y disparo cruzado",
            "Pausa y esperar que se tire",
        ],
        "pesos": {"velocidad": 0.30, "reaccion": 0.30, "agilidad": 0.25, "coordinacion": 0.15},
        "umbral_base": 58,
    },
    "Corner decisivo": {
        "opciones": [
            "Centro al primer palo",
            "Centro al segundo palo",
            "Saque corto para triangular",
            "Centro tenso al área pequeña",
            "Centro al punto de penalti",
        ],
        "pesos": {"coordinacion": 0.35, "fuerza": 0.25, "reaccion": 0.25, "agilidad": 0.15},
        "umbral_base": 55,
    },
}

# Penalizaciones de ambiente hostil (Beilock 2010; Baumeister 1984)
PENALIZACIONES = {
    "Público hostil":        {"velocidad": -0.08, "coordinacion": -0.10, "agilidad": -0.06},
    "Marcador adverso 1-0":  {"fuerza": -0.05, "coordinacion": -0.07},
    "Marcador adverso 2-0":  {"fuerza": -0.12, "coordinacion": -0.15, "resistencia": -0.08},
    # Bangsbo et al. (2006); Mohr et al. (2003)
    "Minuto crítico 75-90":  {"resistencia": -0.10, "velocidad": -0.08},
}


def _jugador_map() -> dict:
    """Return {nombre: dict} for all players."""
    return {j["nombre"]: j for j in JUGADORES_CHILE}


def _equipos() -> list:
    return sorted({j["equipo"] for j in JUGADORES_CHILE})


def _calcular_prob_exito(jugador: dict, situacion: str, atribs_efectivos: dict | None = None) -> float:
    """
    Weighted average of relevant attributes normalised to 0-100.
    Returns probability of success as a percentage (0–100).
    If atribs_efectivos is provided it uses those values instead of raw player attrs.
    """
    pesos = SITUACIONES[situacion]["pesos"]
    base = atribs_efectivos if atribs_efectivos else jugador
    score = sum(base.get(a, 0) * w for a, w in pesos.items())
    # scale so 100 in every attr → 100 prob
    return round(score, 1)


def _aplicar_presion(jugador: dict, factores: list) -> dict:
    """
    Returns a new dict of effective attributes after applying pressure penalties.
    Penalties are cumulative (Beilock 2010; Baumeister 1984).
    """
    efectivos = {a: float(jugador[a]) for a in ATRIBS}
    for factor in factores:
        for atrib, pct in PENALIZACIONES.get(factor, {}).items():
            efectivos[atrib] = max(0.0, efectivos[atrib] * (1 + pct))
    return efectivos


def _score_resiliencia(normal: dict, presion: dict) -> float:
    """
    Resilience score = 100 × mean(presion_values) / mean(normal_values).
    Higher = player degrades less under pressure.
    """
    media_n = sum(normal[a] for a in ATRIBS) / len(ATRIBS)
    media_p = sum(presion[a] for a in ATRIBS) / len(ATRIBS)
    if media_n == 0:
        return 0.0
    return round(100 * media_p / media_n, 2)


# ─────────────────────────────────────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4 = st.tabs([
    "⚡ Simulador de decisiones",
    "🌡️ Ambiente hostil",
    "🏟️ Test de equipo",
    "📋 Historial de sesión",
])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Simulador de decisiones bajo presión
# ═══════════════════════════════════════════════════════════════════════════════

with tab1:
    st.subheader("⚡ Simulador de decisiones bajo presión")
    st.markdown(
        "_Cada clic en un botón de acción consume 25% del 'tiempo disponible'. "
        "Decide antes de agotar el contador. (Beilock, 2010 — cognitión under pressure)_"
    )

    jmap = _jugador_map()
    nombres = sorted(jmap.keys())

    col_a, col_b = st.columns(2)
    with col_a:
        jugador_sel = st.selectbox("Jugador", nombres, key="sim_jugador")
    with col_b:
        situacion_sel = st.selectbox("Situación", list(SITUACIONES.keys()), key="sim_situacion")

    jugador_data = jmap[jugador_sel]

    # Reset counter when player or situation changes
    reset_key = f"{jugador_sel}_{situacion_sel}"
    if st.session_state.get("_last_sim_key") != reset_key:
        st.session_state["sim_progress"] = 100
        st.session_state["sim_locked"] = False
        st.session_state["_last_sim_key"] = reset_key

    # Countdown visual
    progreso = st.session_state["sim_progress"]
    color_barra = "#00a652" if progreso > 50 else ("#f0c040" if progreso > 25 else "#e05252")
    st.markdown(
        f"""
        <div style="margin-bottom:0.5rem">
        <span style="color:#8b93a7;font-size:0.85rem">Tiempo disponible</span>
        </div>
        <div style="background:#2a2f3e;border-radius:8px;height:18px;width:100%">
          <div style="background:{color_barra};width:{progreso}%;height:18px;
                      border-radius:8px;transition:width 0.3s"></div>
        </div>
        <p style="color:{color_barra};font-weight:700;margin-top:4px">{progreso}%</p>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(f"**Escenario:** {jugador_sel} debe ejecutar un/a **{situacion_sel}** "
                f"bajo presión máxima. Elige la acción táctica:")

    opciones = SITUACIONES[situacion_sel]["opciones"]
    decision_tomada = None

    if st.session_state["sim_locked"]:
        st.info("✅ Decisión registrada. Reinicia el simulador para un nuevo intento.")
    elif progreso <= 0:
        st.error("⏰ ¡Tiempo agotado! No tomaste una decisión a tiempo. "
                 "(Beilock 2010 — paralysis under pressure)")
        # Register as failure
        st.session_state["mental_historial"].append({
            "jugador": jugador_sel,
            "situacion": situacion_sel,
            "decision": "— sin decisión —",
            "resultado": "Fallo",
            "probabilidad": 0.0,
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
        })
        st.session_state["sim_locked"] = True
    else:
        cols_btn = st.columns(len(opciones))
        for i, op in enumerate(opciones):
            with cols_btn[i]:
                if st.button(op, key=f"btn_op_{i}"):
                    # Consume 25% of progress
                    st.session_state["sim_progress"] = max(0, progreso - 25)
                    decision_tomada = op

        if decision_tomada:
            prob = _calcular_prob_exito(jugador_data, situacion_sel)
            umbral = SITUACIONES[situacion_sel]["umbral_base"]
            resultado = "Éxito" if prob >= umbral else "Fallo"

            st.session_state["mental_historial"].append({
                "jugador": jugador_sel,
                "situacion": situacion_sel,
                "decision": decision_tomada,
                "resultado": resultado,
                "probabilidad": prob,
                "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
            })
            st.session_state["sim_locked"] = True
            st.rerun()

    # Show last result
    if st.session_state["mental_historial"]:
        ultimo = st.session_state["mental_historial"][-1]
        if ultimo["jugador"] == jugador_sel and ultimo["situacion"] == situacion_sel:
            if ultimo["resultado"] == "Éxito":
                st.success(
                    f"✅ **{ultimo['resultado']}** — Probabilidad calculada: **{ultimo['probabilidad']}%**  \n"
                    f"Los atributos de {jugador_sel} (coordinación {jugador_data['coordinacion']}, "
                    f"reacción {jugador_data['reaccion']}, agilidad {jugador_data['agilidad']}) "
                    f"fueron suficientes para superar el umbral de éxito ({SITUACIONES[situacion_sel]['umbral_base']}%). "
                    f"(Reilly et al., 2000)"
                )
            elif ultimo["resultado"] == "Fallo" and ultimo["decision"] != "— sin decisión —":
                st.error(
                    f"❌ **{ultimo['resultado']}** — Probabilidad calculada: **{ultimo['probabilidad']}%**  \n"
                    f"Los atributos del jugador no alcanzaron el umbral requerido "
                    f"({SITUACIONES[situacion_sel]['umbral_base']}%). "
                    f"Beilock (2010) describe este fenómeno como degradación cognitiva bajo estrés."
                )

    # Reset button
    if st.button("🔄 Nuevo intento", key="btn_reset_sim"):
        st.session_state["sim_progress"] = 100
        st.session_state["sim_locked"] = False
        st.rerun()

    # Show player attributes for reference
    with st.expander("Ver atributos físicos del jugador seleccionado"):
        df_atribs = pd.DataFrame([{a: jugador_data[a] for a in ATRIBS}], index=[jugador_sel])
        st.dataframe(df_atribs, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Simulador de ambiente hostil
# ═══════════════════════════════════════════════════════════════════════════════

with tab2:
    st.subheader("🌡️ Simulador de ambiente hostil")
    st.markdown(
        "_Configuración de factores de presión externos. "
        "Las penalizaciones son acumulativas (Beilock 2010; Baumeister 1984; Bangsbo 2006; Mohr 2003)._"
    )

    jmap2 = _jugador_map()
    nombres2 = sorted(jmap2.keys())

    col_h1, col_h2 = st.columns(2)
    with col_h1:
        jugador_h = st.selectbox("Jugador", nombres2, key="hostil_jugador")
    with col_h2:
        equipo_h = st.selectbox("Equipo (para score grupal)", _equipos(), key="hostil_equipo")

    st.markdown("**Configura el nivel de presión:**")
    col_p1, col_p2, col_p3 = st.columns(3)
    with col_p1:
        pub_hostil = st.checkbox("Público hostil", key="h_pub",
                                 help="−8% velocidad, −10% coordinación, −6% agilidad (Beilock 2010)")
    with col_p2:
        marcador = st.radio("Marcador adverso", ["Ninguno", "1-0", "2-0"], key="h_marc")
    with col_p3:
        minuto = st.radio("Minuto del partido", ["Normal (0-74)", "Crítico (75-90)"], key="h_min")

    # Build factor list
    factores_activos = []
    if pub_hostil:
        factores_activos.append("Público hostil")
    if marcador == "1-0":
        factores_activos.append("Marcador adverso 1-0")
    elif marcador == "2-0":
        factores_activos.append("Marcador adverso 2-0")
    if minuto == "Crítico (75-90)":
        factores_activos.append("Minuto crítico 75-90")

    jdata_h = jmap2[jugador_h]
    normal_vals = {a: float(jdata_h[a]) for a in ATRIBS}
    presion_vals = _aplicar_presion(jdata_h, factores_activos)

    # Radar chart: normal vs presión
    fig_radar = go.Figure()
    cats = ATRIBS + [ATRIBS[0]]  # close the polygon

    fig_radar.add_trace(go.Scatterpolar(
        r=[normal_vals[a] for a in ATRIBS] + [normal_vals[ATRIBS[0]]],
        theta=cats,
        fill="toself",
        name="Rendimiento normal",
        line=dict(color="#00a652", width=2),
        fillcolor="rgba(0,166,82,0.15)",
    ))
    fig_radar.add_trace(go.Scatterpolar(
        r=[presion_vals[a] for a in ATRIBS] + [presion_vals[ATRIBS[0]]],
        theta=cats,
        fill="toself",
        name="Bajo presión",
        line=dict(color="#e05252", width=2),
        fillcolor="rgba(224,82,82,0.15)",
    ))
    fig_radar.update_layout(
        polar=dict(
            bgcolor="#161a23",
            radialaxis=dict(visible=True, range=[0, 100], color="#8b93a7"),
            angularaxis=dict(color="#fafafa"),
        ),
        paper_bgcolor="#0e1117",
        font=dict(color="#fafafa"),
        legend=dict(bgcolor="#161a23", bordercolor="#2a2f3e"),
        title=dict(text=f"Perfil físico — {jugador_h}", font=dict(color="#fafafa")),
        margin=dict(t=60, b=20),
    )
    st.plotly_chart(fig_radar, use_container_width=True)

    # Score de resiliencia individual
    score_ind = _score_resiliencia(normal_vals, presion_vals)
    degradacion = round(100 - score_ind, 2)

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Score de resiliencia", f"{score_ind}%",
                  help="100 × media_bajo_presión / media_normal. Más alto = más resiliente.")
    col_m2.metric("Degradación de rendimiento", f"-{degradacion}%",
                  help="Pérdida promedio de rendimiento físico bajo presión.")
    col_m3.metric("Factores activos", len(factores_activos))

    if factores_activos:
        st.markdown("**Penalizaciones aplicadas:**")
        pen_rows = []
        for f in factores_activos:
            for atrib, pct in PENALIZACIONES[f].items():
                pen_rows.append({"Factor": f, "Atributo": atrib, "Penalización": f"{pct*100:.0f}%"})
        st.dataframe(pd.DataFrame(pen_rows), use_container_width=True, hide_index=True)

    # Scores de resiliencia del equipo seleccionado
    st.markdown("---")
    st.markdown(f"**Score de resiliencia para todos los jugadores de {equipo_h}:**")

    equipo_jugadores = [j for j in JUGADORES_CHILE if j["equipo"] == equipo_h]
    scores_equipo = []
    for j in equipo_jugadores:
        n = {a: float(j[a]) for a in ATRIBS}
        p = _aplicar_presion(j, factores_activos)
        sc = _score_resiliencia(n, p)
        scores_equipo.append({"Jugador": j["nombre"], "Posición": j["posicion"],
                               "Score resiliencia": sc})

    df_equipo_sc = pd.DataFrame(scores_equipo).sort_values("Score resiliencia", ascending=False)
    st.dataframe(df_equipo_sc, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Test de resiliencia del equipo
# ═══════════════════════════════════════════════════════════════════════════════

with tab3:
    st.subheader("🏟️ Test de resiliencia del equipo")
    st.markdown(
        "_10 escenarios de presión distintos simulados por jugador con semilla fija "
        "para garantizar reproducibilidad. Ranking de resiliencia media._"
    )

    equipo_test = st.selectbox("Equipo chileno", _equipos(), key="test_equipo")

    jugadores_test = [j for j in JUGADORES_CHILE if j["equipo"] == equipo_test]

    # 10 escenarios: combinaciones de factores de presión con semilla fija por jugador
    # Universo de factores individuales (excluyendo marcadores incompatibles)
    _FACTOR_POOL = [
        [],
        ["Público hostil"],
        ["Marcador adverso 1-0"],
        ["Marcador adverso 2-0"],
        ["Minuto crítico 75-90"],
        ["Público hostil", "Marcador adverso 1-0"],
        ["Público hostil", "Marcador adverso 2-0"],
        ["Público hostil", "Minuto crítico 75-90"],
        ["Marcador adverso 1-0", "Minuto crítico 75-90"],
        ["Público hostil", "Marcador adverso 2-0", "Minuto crítico 75-90"],
    ]  # exactly 10 scenarios

    rankings = []
    for jugador_t in jugadores_test:
        # Semilla fija por jugador (nombre hash → deterministic)
        rng = random.Random(hash(jugador_t["nombre"]) % (2**32))
        escenarios = rng.sample(_FACTOR_POOL, k=10)

        scores_escs = []
        for factores_esc in escenarios:
            n = {a: float(jugador_t[a]) for a in ATRIBS}
            p = _aplicar_presion(jugador_t, factores_esc)
            scores_escs.append(_score_resiliencia(n, p))

        score_medio = round(sum(scores_escs) / len(scores_escs), 2)
        rankings.append({
            "Jugador": jugador_t["nombre"],
            "Posición": jugador_t["posicion"],
            "Score resiliencia (media 10 esc.)": score_medio,
        })

    df_rank = (
        pd.DataFrame(rankings)
        .sort_values("Score resiliencia (media 10 esc.)", ascending=False)
        .reset_index(drop=True)
    )
    df_rank.index = df_rank.index + 1  # 1-based ranking

    # Horizontal bar chart
    fig_bar = go.Figure(go.Bar(
        x=df_rank["Score resiliencia (media 10 esc.)"],
        y=df_rank["Jugador"],
        orientation="h",
        marker=dict(
            color=df_rank["Score resiliencia (media 10 esc.)"],
            colorscale=[[0, "#e05252"], [0.5, "#f0c040"], [1, "#00a652"]],
            showscale=True,
            colorbar=dict(title=dict(text="Score", font=dict(color="#fafafa")),
                          tickfont=dict(color="#fafafa")),
        ),
        text=df_rank["Score resiliencia (media 10 esc.)"].apply(lambda x: f"{x}%"),
        textposition="outside",
        textfont=dict(color="#fafafa"),
    ))
    fig_bar.update_layout(
        paper_bgcolor="#0e1117",
        plot_bgcolor="#161a23",
        font=dict(color="#fafafa"),
        xaxis=dict(title="Score de resiliencia (%)", range=[0, 110],
                   color="#8b93a7", gridcolor="#2a2f3e"),
        yaxis=dict(autorange="reversed", color="#fafafa"),
        title=dict(text=f"Ranking de resiliencia — {equipo_test}", font=dict(color="#fafafa")),
        margin=dict(l=200, r=60, t=60, b=40),
        height=max(400, len(jugadores_test) * 38),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

    # Full ranking table
    st.dataframe(df_rank, use_container_width=True)

    # Recommendation: top 3
    top3 = df_rank.head(3)
    st.markdown("---")
    st.markdown("### 🏆 Jugadores recomendados para momentos críticos del partido")
    for i, row in top3.iterrows():
        st.success(
            f"**#{i} {row['Jugador']}** ({row['Posición']}) — "
            f"Score de resiliencia: **{row['Score resiliencia (media 10 esc.)']}%**"
        )
    st.caption(
        "Recomendación basada en la menor degradación de atributos físicos bajo presión "
        "acumulada (Beilock 2010; Baumeister 1984; Bangsbo et al. 2006)."
    )

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — Historial de sesión
# ═══════════════════════════════════════════════════════════════════════════════

with tab4:
    st.subheader("📋 Historial de sesión")
    st.markdown("_Registro de todas las decisiones tomadas en la Sección 1 durante esta sesión._")

    historial = st.session_state.get("mental_historial", [])

    if not historial:
        st.info("Aún no hay decisiones registradas. Ve a la pestaña **Simulador de decisiones** y toma acciones.")
    else:
        df_hist = pd.DataFrame(historial)

        st.dataframe(df_hist, use_container_width=True, hide_index=True)

        # Aggregate metrics
        total = len(df_hist)
        exitos = (df_hist["resultado"] == "Éxito").sum()
        tasa_acierto = round(exitos / total * 100, 1) if total > 0 else 0.0
        prob_media = round(df_hist["probabilidad"].mean(), 1)

        col_h1, col_h2, col_h3 = st.columns(3)
        col_h1.metric("Total de intentos", total)
        col_h2.metric("Tasa de acierto real", f"{tasa_acierto}%")
        col_h3.metric("Rendimiento esperado (media probs)", f"{prob_media}%",
                      help="Media de probabilidades de éxito calculadas para los jugadores elegidos.")

        # Comparison real vs expected
        gap = round(tasa_acierto - prob_media, 1)
        gap_label = f"+{gap}%" if gap >= 0 else f"{gap}%"
        gap_color = "#00a652" if gap >= 0 else "#e05252"
        st.markdown(
            f"<p style='font-size:1.1rem'>Diferencia tasa real vs rendimiento esperado: "
            f"<strong style='color:{gap_color}'>{gap_label}</strong></p>",
            unsafe_allow_html=True,
        )
        if gap > 0:
            st.success("Tu tasa de acierto supera el rendimiento esperado por los atributos del jugador. "
                       "(Baumeister 1984 — high expectation performance effect)")
        elif gap < -10:
            st.warning("Tu tasa de acierto está por debajo del rendimiento esperado. "
                       "Posible efecto de 'choking under pressure' (Beilock 2010).")
        else:
            st.info("Tu tasa de acierto es consistente con el rendimiento esperado por los atributos.")

        # Per-player breakdown
        if df_hist["jugador"].nunique() > 1:
            st.markdown("---")
            st.markdown("**Desglose por jugador:**")
            by_player = (
                df_hist.groupby("jugador")
                .agg(
                    intentos=("resultado", "count"),
                    exitos=("resultado", lambda x: (x == "Éxito").sum()),
                    tasa_real=("resultado", lambda x: round((x == "Éxito").sum() / len(x) * 100, 1)),
                    prob_media=("probabilidad", lambda x: round(x.mean(), 1)),
                )
                .reset_index()
            )
            by_player["gap"] = (by_player["tasa_real"] - by_player["prob_media"]).round(1)
            st.dataframe(by_player, use_container_width=True, hide_index=True)

    # Clear history button
    st.markdown("---")
    if st.button("🗑️ Limpiar historial", key="btn_clear_hist"):
        st.session_state["mental_historial"] = []
        st.rerun()
