# ⚽ Ciencia del Futbolista Pro

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)
[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> Plataforma de análisis deportivo basada en evidencia científica para entrenadores que quieren tomar decisiones con datos — ahora potenciada con módulos de **Inteligencia Artificial** y datos de la **Primera División de Chile 2026**.

---

## 🎯 ¿Qué es esto?

**Ciencia del Futbolista Pro** combina la literatura científica sobre fisiología del fútbol con visualización de datos interactiva e inteligencia artificial. Permite a entrenadores y analistas deportivos:

- Construir el mejor once posible basado en atributos físicos medibles
- Analizar el perfil físico de su propio equipo frente al ideal científico por posición
- Detectar déficits individuales y recibir recomendaciones de ejercicios específicos
- Simular formaciones y predecir tácticas con modelos de IA
- Gestionar carga de trabajo y reducir riesgo de lesiones con ACWR
- Entrenar bajo presión con simuladores de decisiones y test de resiliencia
- Exportar informes en PDF listos para presentar

> Los ratings (0–100) son estimaciones basadas en rasgos documentados públicamente, no mediciones de laboratorio.

---

## 🖥️ Páginas

| Página | Descripción |
|--------|-------------|
| 📊 Dashboard | KPIs globales, distribución de atributos, ranking interactivo y jugador del día |
| 🏆 Equipo Perfecto | Arma el mejor once histórico eligiendo formación, época y ponderación de atributos |
| 🔬 Ciencia del Futbolista | Perfil físico ideal por posición con heatmaps, radares y referencias científicas |
| ⚔️ Duelo de Jugadores | Compara hasta 3 jugadores en un radar superpuesto |
| 📋 Mi Equipo | Sube tu CSV, analiza gaps vs. ideal y exporta informe PDF |
| 💪 Plan de Mejora | Déficits por atributo → ejercicios específicos por posición |
| 🗂️ Base de Jugadores | 133 jugadores de la Primera División Chile 2026 con ficha completa y atributos |
| 🤖 IA Predictiva | Simulación de formaciones y predicción táctica con modelos de IA |
| ⏱️ IA Tiempo Real | Simulador de partido con modelo de fatiga y ajuste táctico en tiempo real |
| 🎯 IA Balón Parado | Posicionamiento óptimo y zonas de peligro en jugadas a balón parado |
| 💊 IA Carga de Trabajo | ACWR, índice de riesgo de lesión y gestión de carga individualizada |
| 🧠 Entrenamiento Mental | Simulador de decisiones bajo presión, Coach Whisperer y test de resiliencia |

---

## 🇨🇱 Base de Jugadores Chile 2026

La plataforma incluye **133 jugadores** de **12 clubes** de la Primera División de Chile 2026:

| Club |
|------|
| Colo-Colo |
| Universidad de Chile |
| Universidad Católica |
| Cobreloa |
| Cobresal |
| Deportes Iquique |
| Huachipato |
| Audax Italiano |
| Palestino |
| O'Higgins |
| Everton |
| Deportes Antofagasta |

Cada jugador cuenta con ficha completa: posición, club, atributos físicos (velocidad, resistencia, fuerza, agilidad, técnica) y rating general calculado con ponderación científica por posición.

---

## 📐 Evidencia científica utilizada

| Autor | Año | Hallazgo clave |
|-------|-----|----------------|
| Stolen et al. | 2005 | Demandas fisiológicas generales del fútbol |
| Bangsbo et al. | 2006 | Metabolismo energético en competición |
| Faude et al. | 2012 | Sprints y acciones decisivas |
| Reilly et al. | 2000 | Perfil antropométrico por posición |
| Mohr et al. | 2003 | Distancia e intensidad por demarcación |
| Ekstrand et al. | 2011 | Epidemiología de lesiones |
| Haugen et al. | 2014 | Velocidad máxima en fútbol profesional |
| Beilock et al. | 2010 | Psicología deportiva: choking under pressure |
| Baumeister et al. | 1984 | Presión y rendimiento: teoría del ahogamiento |

---

## 🚀 Ejecutar en local

```bash
git clone https://github.com/AngelTroncoso/Ciencia-del-futbolista.git
cd Ciencia-del-futbolista
pip install -r requirements.txt
streamlit run app.py
```

Abre http://localhost:8501 en tu navegador.

---

## ☁️ Desplegar en Streamlit Community Cloud

1. Haz fork o usa este repositorio directamente.
2. Ve a [share.streamlit.io](https://share.streamlit.io) e inicia sesión con GitHub.
3. Clic en **New app** → selecciona este repositorio, rama `main`, archivo `app.py`.
4. Clic en **Deploy**. No requiere secrets ni variables de entorno.

---

## 📂 Estructura del proyecto

```
├── app.py                        # Entrada principal
├── app_pages/
│   ├── dashboard.py              # Dashboard con KPIs y rankings
│   ├── ciencia.py                # Ciencia del futbolista
│   ├── duelo.py                  # Comparador de jugadores
│   ├── equipo.py                 # Constructor del equipo perfecto
│   ├── jugadores.py              # Base de jugadores Chile 2026
│   ├── mi_equipo.py              # Análisis del equipo propio
│   ├── plan_mejora.py            # Recomendaciones de ejercicios
│   ├── ia_predictiva.py          # IA Predictiva: simulación de formaciones
│   ├── ia_tiempo_real.py         # IA Tiempo Real: modelo de fatiga
│   ├── ia_balon_parado.py        # IA Balón Parado: zonas de peligro
│   ├── ia_carga_trabajo.py       # IA Carga de Trabajo: ACWR y riesgo de lesión
│   └── entrenamiento_mental.py   # Entrenamiento Mental: Coach Whisperer
├── utils/
│   ├── data.py                   # Base de datos de jugadores
│   ├── engine.py                 # Motor de selección y perfiles ideales
│   ├── geo.py                    # Utilidades geográficas
│   ├── i18n.py                   # Internacionalización (ES/EN)
│   ├── pdf_export.py             # Generación de informes PDF
│   ├── players.py                # Helpers de jugadores
│   ├── stats.py                  # Estadísticas y métricas
│   └── styles.py                 # CSS personalizado
├── .streamlit/
│   └── config.toml               # Tema oscuro profesional
└── requirements.txt
```

---

## 🛠️ Stack tecnológico

- **Streamlit** — interfaz web interactiva
- **Plotly** — visualizaciones interactivas (radar, violin, heatmap, bar)
- **fpdf2** — generación de informes PDF
- **Pandas** — manipulación de datos
- **Matplotlib** — campo de fútbol y gráficos estáticos
- **Scikit-learn** — modelos predictivos de IA
- **NumPy** — cálculos numéricos y simulaciones

---

## 👤 Autor

**Ángel Troncoso**  
Analista de datos deportivos | Ciencia del rendimiento físico

[![LinkedIn](https://img.shields.io/badge/LinkedIn-blue?logo=linkedin)](https://linkedin.com) [![GitHub](https://img.shields.io/badge/GitHub-black?logo=github)](https://github.com/AngelTroncoso)

> Los ratings de 0 a 100 son estimaciones basadas en rasgos documentados de cada jugador, no mediciones directas de laboratorio.
