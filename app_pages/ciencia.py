import pandas as pd
import streamlit as st

from utils.data import load_players

POSITIONS_ES = {
    "GK": "Portero", "CB": "Central", "LB": "Lateral izq.", "RB": "Lateral der.",
    "DM": "Pivote", "CM": "Centrocampista", "AM": "Mediapunta",
    "LW": "Extremo izq.", "RW": "Extremo der.", "ST": "Delantero",
}

st.title("Ciencia del futbolista perfecto")
st.markdown(
    "Requisitos fisicos por demarcacion segun la literatura cientifica. Los valores "
    "son rangos tipicos de futbolistas de elite; usalos como referencia al ajustar los "
    "pesos del constructor de equipo."
)

st.header("Requisitos por demarcacion", divider="green")
req = pd.DataFrame([
    {"Demarcacion": "Portero", "Altura ideal (cm)": "188-195",
     "VO2max (ml/kg/min)": "45-55", "Sprint max (km/h)": "no decisivo",
     "Clave fisica": "Envergadura, potencia de salto y agilidad de reaccion"},
    {"Demarcacion": "Central", "Altura ideal (cm)": "183-190",
     "VO2max (ml/kg/min)": "55-65", "Sprint max (km/h)": "30-34",
     "Clave fisica": "Fuerza en duelos aereos y estatura para balones largos"},
    {"Demarcacion": "Lateral", "Altura ideal (cm)": "175-182",
     "VO2max (ml/kg/min)": "60-70", "Sprint max (km/h)": "32-36",
     "Clave fisica": "Sprints repetidos por banda durante 90 minutos"},
    {"Demarcacion": "Centrocampista", "Altura ideal (cm)": "172-182",
     "VO2max (ml/kg/min)": "62-72", "Sprint max (km/h)": "30-34",
     "Clave fisica": "Mayor distancia recorrida por partido (10-12 km)"},
    {"Demarcacion": "Extremo", "Altura ideal (cm)": "170-180",
     "VO2max (ml/kg/min)": "58-68", "Sprint max (km/h)": "33-37",
     "Clave fisica": "Aceleracion y velocidad punta en distancias cortas"},
    {"Demarcacion": "Delantero", "Altura ideal (cm)": "175-188",
     "VO2max (ml/kg/min)": "55-68", "Sprint max (km/h)": "33-36",
     "Clave fisica": "Explosividad en los primeros metros y remate"},
])
st.dataframe(req, hide_index=True)

st.header("Hallazgos clave de la literatura", divider="green")
findings = [
    ("Distancia por partido",
     "Los jugadores de elite recorren 10-12 km por partido, con 150-250 acciones intensas "
     "breves y un sprint cada ~90 segundos (Stolen et al., 2005; Bangsbo et al., 2006)."),
    ("El sprint decide",
     "Los sprints en linea recta son la accion mas frecuente antes de un gol, sobre todo "
     "los primeros metros de aceleracion (Faude et al., 2012)."),
    ("Velocidad punta",
     "Los sprints maximos de futbolistas de elite alcanzan 30-36 km/h y la mayoria ocurren "
     "en distancias menores a 30 metros (Haugen et al., 2014)."),
    ("La resistencia aerobica manda en el centro del campo",
     "El VO2max de un futbolista de elite ronda 55-70 ml/kg/min; los centrocampistas, los que "
     "mas corren, presentan los valores mas altos (Stolen et al., 2005)."),
    ("Altura segun demarcacion",
     "Porteros y centrales son significativamente mas altos y pesados; los extremos y "
     "mediapuntas, mas bajos y agiles (Reilly et al., 2000; Bloomfield et al., 2007)."),
    ("El cansancio final",
     "El rendimiento cae en los ultimos 15 minutos: la distancia de sprint y el numero de "
     "acciones intensas disminuyen (Mohr et al., 2003). Eso explica el peso de la resistencia."),
    ("Lesiones y fisico",
     "Los isquiotibiales son la lesion muscular mas frecuente en futbol profesional; un buen "
     "trabajo de fuerza y resistencia reduce el riesgo (Ekstrand et al., 2011)."),
]
for title, body in findings:
    with st.container(border=True):
        st.subheader(title)
        st.write(body)

st.header("Perfil fisico de los jugadores de la base de datos", divider="green")
df = load_players().copy()
df["demarcacion"] = df["posicion"].map(POSITIONS_ES)

st.caption("Velocidad frente a resistencia estimadas; cada punto es un jugador legendario.")
st.scatter_chart(df, x="velocidad", y="resistencia", color="demarcacion", size="altura_cm")

st.subheader("Altura por demarcacion")
height_stats = (
    df.groupby("demarcacion")["altura_cm"].agg(["min", "max"]).reset_index()
    .rename(columns={"min": "Minima", "max": "Maxima"})
)
st.bar_chart(height_stats, x="demarcacion", y=["Minima", "Maxima"], horizontal=True)

with st.expander("Referencias bibliograficas"):
    st.markdown(
        "- Stolen, T. et al. (2005). *Physiology of soccer: an update*. Sports Medicine, 35(6).\n"
        "- Bangsbo, J. et al. (2006). *Physical and metabolic demands of training and match-play in "
        "the elite football player*. Journal of Sports Sciences, 24(7).\n"
        "- Faude, O., Koch, T. y Meyer, T. (2012). *Straight sprinting is the most frequent action in "
        "goal situations in professional football*. Journal of Sports Sciences, 30(7).\n"
        "- Reilly, T. et al. (2000). *Anthropometric and physiological predispositions for elite "
        "soccer*. Journal of Sports Sciences, 18(9).\n"
        "- Bloomfield, J., Polman, R. y Butterly, R. (2007). *Physical demands of different positions "
        "in FA Premier League soccer*. Journal of Sports Science and Medicine, 6.\n"
        "- Mohr, M., Krustrup, P. y Bangsbo, J. (2003). *Match performance of high-standard soccer "
        "players*. Journal of Sports Sciences, 21.\n"
        "- Ekstrand, J., Hagglund, M. y Walden, M. (2011). *Epidemiology of muscle injuries in "
        "professional football*. American Journal of Sports Medicine, 39(6).\n"
        "- Haugen, T. et al. (2014). *The training and development of elite sprint performance*. "
        "Sports Medicine."
    )
